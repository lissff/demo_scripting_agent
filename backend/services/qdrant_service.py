import logging
import uuid
import httpx
import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from models.schemas import ScriptOption
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    Range,
    VectorParams,
)
from sentence_transformers import SentenceTransformer
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class QdrantService:
    """Service for interacting with Qdrant vector database"""

    def __init__(self):
        self.host = settings.qdrant_host
        self.port = settings.qdrant_port
        self.collection_name = settings.qdrant_collection_name
        self.vector_dimension = settings.vector_dimension

        # Initialize Qdrant client
        self.client = QdrantClient(host=self.host, port=self.port)

        # Initialize sentence transformer for embeddings
        self.embedding_model = SentenceTransformer(settings.embedding_model)

        # Initialize Ollama client for AI-powered search
        self.ollama_client = httpx.AsyncClient(timeout=30.0)
        self.ollama_base_url = settings.ollama_base_url
        self.ollama_model = settings.ollama_model

        # Ensure collection exists
        self._ensure_collection()

    def _ensure_collection(self):
        """Ensure the collection exists, create if it doesn't"""
        try:
            collections = self.client.get_collections()
            collection_names = [col.name for col in collections.collections]

            if self.collection_name not in collection_names:
                logger.info(f"Creating collection: {self.collection_name}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_dimension, distance=Distance.COSINE
                    ),
                )

                # Create payload indexes for efficient filtering
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name="script_type",
                    field_schema="keyword",
                )
                self.client.create_payload_index(
                    collection_name=self.collection_name, field_name="tone", field_schema="keyword"
                )
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name="created_at",
                    field_schema="datetime",
                )

                logger.info(f"Collection {self.collection_name} created successfully")
            else:
                logger.info(f"Collection {self.collection_name} already exists")

        except Exception as e:
            logger.error(f"Failed to ensure collection: {e}")
            raise

    async def health_check(self) -> bool:
        """Check if Qdrant service is healthy"""
        try:
            collections = self.client.get_collections()
            return True
        except Exception as e:
            logger.error(f"Qdrant health check failed: {e}")
            return False

    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding for given text"""
        try:
            embedding = self.embedding_model.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise

    async def store_script(
        self, script: ScriptOption, metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Store a script in the vector database"""

        try:
            # Generate embedding for the script content
            embedding = self.get_embedding(script.content)

            # Prepare payload
            payload = {
                "script_id": script.id,
                "content": script.content,
                "tone": script.tone.value,
                "length": script.length,
                "relevance_score": script.relevance_score,
                "compliance_score": script.compliance_score,
                "script_type": "sales_script",
                "created_at": script.generated_at.isoformat(),
                "metadata": metadata or {},
            }

            # Create point
            point = PointStruct(id=str(uuid.uuid4()), vector=embedding, payload=payload)

            # Insert into collection
            self.client.upsert(collection_name=self.collection_name, points=[point])

            logger.info(f"Stored script {script.id} in vector database")
            return point.id

        except Exception as e:
            logger.error(f"Failed to store script: {e}")
            raise

    async def search_similar_scripts(
        self,
        query: str,
        limit: int = 10,
        score_threshold: float = 0.7,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[ScriptOption, float]]:
        """Search for similar scripts based on query"""

        try:
            # Generate embedding for query
            query_embedding = self.get_embedding(query)

            # Build search filters
            search_filters = self._build_search_filters(filters)

            # Perform search
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=search_filters,
                limit=limit,
                score_threshold=score_threshold,
            )

            # Convert results to ScriptOption objects
            similar_scripts = []
            for result in search_results:
                try:
                    script_option = ScriptOption(
                        id=result.payload.get("script_id", ""),
                        content=result.payload.get("content", ""),
                        tone=result.payload.get("tone", "sophisticated"),
                        length=result.payload.get("length", 0),
                        relevance_score=result.score,
                        compliance_score=result.payload.get("compliance_score", 0.0),
                        generated_at=datetime.fromisoformat(
                            result.payload.get("created_at", datetime.utcnow().isoformat())
                        ),
                        metadata=result.payload.get("metadata", {}),
                    )
                    similar_scripts.append((script_option, result.score))
                except Exception as e:
                    logger.warning(f"Failed to parse search result: {e}")
                    continue

            logger.info(f"Found {len(similar_scripts)} similar scripts")
            return similar_scripts

        except Exception as e:
            logger.error(f"Failed to search similar scripts: {e}")
            raise

    def _build_search_filters(self, filters: Optional[Dict[str, Any]]) -> Optional[Filter]:
        """Build search filters for Qdrant"""
        if not filters:
            return None

        conditions = []

        # Tone filter
        if "tone" in filters:
            conditions.append(FieldCondition(key="tone", match=MatchValue(value=filters["tone"])))

        # Script type filter
        if "script_type" in filters:
            conditions.append(
                FieldCondition(key="script_type", match=MatchValue(value=filters["script_type"]))
            )

        # Date range filter
        if "date_from" in filters or "date_to" in filters:
            date_conditions = []
            if "date_from" in filters:
                date_conditions.append(
                    FieldCondition(key="created_at", range=Range(gte=filters["date_from"]))
                )
            if "date_to" in filters:
                date_conditions.append(
                    FieldCondition(key="created_at", range=Range(lte=filters["date_to"]))
                )
            conditions.extend(date_conditions)

        # Length range filter
        if "min_length" in filters or "max_length" in filters:
            length_conditions = []
            if "min_length" in filters:
                length_conditions.append(
                    FieldCondition(key="length", range=Range(gte=filters["min_length"]))
                )
            if "max_length" in filters:
                length_conditions.append(
                    FieldCondition(key="length", range=Range(lte=filters["max_length"]))
                )
            conditions.extend(length_conditions)

        if conditions:
            return Filter(must=conditions)

        return None

    async def store_feedback(
        self, script_id: str, feedback: Dict[str, Any], customer_segment: str, product_category: str
    ) -> str:
        """Store feedback for learning and improvement"""

        try:
            # Create feedback text for embedding
            feedback_text = f"Feedback for script {script_id}: {feedback.get('comments', '')} Customer segment: {customer_segment} Product category: {product_category}"

            # Generate embedding
            embedding = self.get_embedding(feedback_text)

            # Prepare payload
            payload = {
                "feedback_id": str(uuid.uuid4()),
                "script_id": script_id,
                "feedback_type": feedback.get("feedback_type", "neutral"),
                "rating": feedback.get("rating", 3),
                "comments": feedback.get("comments", ""),
                "customer_segment": customer_segment,
                "product_category": product_category,
                "feedback_type": "customer_feedback",
                "created_at": datetime.utcnow().isoformat(),
                "metadata": feedback,
            }

            # Create point
            point = PointStruct(id=str(uuid.uuid4()), vector=embedding, payload=payload)

            # Insert into collection
            self.client.upsert(collection_name=self.collection_name, points=[point])

            logger.info(f"Stored feedback for script {script_id}")
            return point.id

        except Exception as e:
            logger.error(f"Failed to store feedback: {e}")
            raise

    async def get_learning_insights(
        self,
        customer_segment: Optional[str] = None,
        product_category: Optional[str] = None,
        days_back: int = 30,
    ) -> Dict[str, Any]:
        """Get learning insights from stored data"""

        try:
            # Build filters for recent feedback
            from_date = (datetime.utcnow() - timedelta(days=days_back)).isoformat()

            filters = Filter(
                must=[
                    FieldCondition(
                        key="feedback_type", match=MatchValue(value="customer_feedback")
                    ),
                    FieldCondition(key="created_at", range=Range(gte=from_date)),
                ]
            )

            if customer_segment:
                filters.must.append(
                    FieldCondition(key="customer_segment", match=MatchValue(value=customer_segment))
                )

            if product_category:
                filters.must.append(
                    FieldCondition(key="product_category", match=MatchValue(value=product_category))
                )

            # Search for feedback
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=[0.0] * self.vector_dimension,  # Dummy vector for filtering only
                query_filter=filters,
                limit=1000,
            )

            # Analyze feedback
            insights = {
                "total_feedback": len(search_results),
                "average_rating": 0.0,
                "feedback_by_type": {},
                "top_issues": [],
                "recommendations": [],
            }

            if search_results:
                ratings = [r.payload.get("rating", 0) for r in search_results]
                insights["average_rating"] = sum(ratings) / len(ratings)

                # Count feedback types
                for result in search_results:
                    feedback_type = result.payload.get("feedback_type", "unknown")
                    insights["feedback_by_type"][feedback_type] = (
                        insights["feedback_by_type"].get(feedback_type, 0) + 1
                    )

            logger.info(f"Generated learning insights for {len(search_results)} feedback entries")
            return insights

        except Exception as e:
            logger.error(f"Failed to get learning insights: {e}")
            raise

    async def close(self):
        """Close the Qdrant client"""
        try:
            self.client.close()
        except Exception as e:
            logger.error(f"Error closing Qdrant client: {e}")

    async def ai_powered_search(
        self,
        query: str,
        customer_context: Optional[Dict[str, Any]] = None,
        product_context: Optional[Dict[str, Any]] = None,
        limit: int = 10
    ) -> Dict[str, Any]:
        """AI-powered semantic search with context understanding"""
        try:
            # Use AI to enhance the search query
            enhanced_query = await self._enhance_search_query(
                query, customer_context, product_context
            )
            
            # Generate embedding for enhanced query
            query_embedding = self.get_embedding(enhanced_query)
            
            # Perform vector search
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                with_payload=True
            )
            
            # Use AI to analyze and rank results
            ranked_results = await self._ai_rank_results(
                search_results, query, customer_context, product_context
            )
            
            return {
                "success": True,
                "query": query,
                "enhanced_query": enhanced_query,
                "results": ranked_results,
                "total_found": len(ranked_results),
                "search_metadata": {
                    "ai_enhanced": True,
                    "context_used": bool(customer_context or product_context),
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"AI-powered search failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "fallback_results": await self._fallback_search(query, limit)
            }

    async def _enhance_search_query(
        self,
        query: str,
        customer_context: Optional[Dict[str, Any]] = None,
        product_context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Use AI to enhance search query with context understanding"""
        try:
            context_info = ""
            if customer_context:
                context_info += f"\nCustomer Context: {json.dumps(customer_context, indent=2)}"
            if product_context:
                context_info += f"\nProduct Context: {json.dumps(product_context, indent=2)}"
            
            prompt = f"""You are an expert search query optimizer for luxury retail. Enhance this search query to find the most relevant sales scripts:

ORIGINAL QUERY: {query}

CONTEXT INFORMATION:{context_info}

ENHANCEMENT REQUIREMENTS:
1. Expand the query with relevant synonyms and related terms
2. Include luxury-specific terminology and concepts
3. Consider customer context and preferences
4. Incorporate product-specific language
5. Maintain the original intent while improving searchability

Respond with ONLY the enhanced query, no explanations:"""

            response = await self.ollama_client.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 200,
                        "top_k": 20,
                        "top_p": 0.8,
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                enhanced_query = result.get("response", "").strip()
                return enhanced_query if enhanced_query else query
            else:
                return query  # Fallback to original query
                
        except Exception as e:
            logger.warning(f"Query enhancement failed: {e}")
            return query  # Fallback to original query

    async def _ai_rank_results(
        self,
        search_results: List[Any],
        original_query: str,
        customer_context: Optional[Dict[str, Any]] = None,
        product_context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Use AI to intelligently rank and score search results"""
        try:
            if not search_results:
                return []
            
            # Prepare results for AI analysis
            results_data = []
            for result in search_results:
                results_data.append({
                    "id": result.id,
                    "score": result.score,
                    "content": result.payload.get("content", ""),
                    "tone": result.payload.get("tone", ""),
                    "customer_segment": result.payload.get("customer_segment", ""),
                    "metadata": result.payload
                })
            
            context_info = ""
            if customer_context:
                context_info += f"\nCustomer Context: {json.dumps(customer_context, indent=2)}"
            if product_context:
                context_info += f"\nProduct Context: {json.dumps(product_context, indent=2)}"
            
            prompt = f"""You are an expert sales script evaluator. Rank these search results by relevance to the query and context:

ORIGINAL QUERY: {original_query}
CONTEXT:{context_info}

SEARCH RESULTS:
{json.dumps(results_data, indent=2)}

RANKING REQUIREMENTS:
1. Score each result from 0.0 to 1.0 based on relevance
2. Consider semantic similarity, tone match, and context alignment
3. Prioritize results that best match the customer and product context
4. Provide a brief reasoning for each score

Respond with JSON:
{{
    "ranked_results": [
        {{
            "id": "result_id",
            "relevance_score": 0.0-1.0,
            "reasoning": "brief explanation",
            "recommended_use": "when to use this script"
        }}
    ]
}}"""

            response = await self.ollama_client.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,
                        "num_predict": 500,
                        "top_k": 20,
                        "top_p": 0.8,
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = result.get("response", "").strip()
                
                try:
                    ranking_data = json.loads(analysis)
                    ranked_results = ranking_data.get("ranked_results", [])
                    
                    # Merge AI ranking with original results
                    for i, ranked in enumerate(ranked_results):
                        if i < len(results_data):
                            results_data[i]["ai_relevance_score"] = ranked.get("relevance_score", 0.0)
                            results_data[i]["ai_reasoning"] = ranked.get("reasoning", "")
                            results_data[i]["ai_recommendation"] = ranked.get("recommended_use", "")
                    
                    # Sort by AI relevance score
                    results_data.sort(key=lambda x: x.get("ai_relevance_score", 0.0), reverse=True)
                    return results_data
                    
                except json.JSONDecodeError:
                    logger.warning("Failed to parse AI ranking, using original scores")
                    return results_data
            else:
                return results_data  # Fallback to original results
                
        except Exception as e:
            logger.warning(f"AI ranking failed: {e}")
            return [{"id": r.id, "score": r.score, "content": r.payload.get("content", ""), "metadata": r.payload} for r in search_results]

    async def _fallback_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Fallback search when AI enhancement fails"""
        try:
            query_embedding = self.get_embedding(query)
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                with_payload=True
            )
            
            return [{"id": r.id, "score": r.score, "content": r.payload.get("content", ""), "metadata": r.payload} for r in search_results]
        except Exception as e:
            logger.error(f"Fallback search failed: {e}")
            return []
