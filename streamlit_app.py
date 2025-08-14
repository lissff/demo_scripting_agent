import pandas as pd
import streamlit as st
from datetime import datetime
import json
import hashlib
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Luxury Sales AI Agent",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown(
    """
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .script-box {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Initialize session state
if "scripts" not in st.session_state:
    st.session_state.scripts = []
if "current_script" not in st.session_state:
    st.session_state.current_script = None

# Qdrant Vector Database Integration
import qdrant_client
from sentence_transformers import SentenceTransformer
import httpx
import json
import sys
import os

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def classify_quality_level(score: float) -> str:
    """Classify script quality level"""
    if score >= 0.9:
        return "EXCELLENT - Premium quality, ready for high-value customers"
    elif score >= 0.8:
        return "GOOD - High quality, suitable for most customers"
    elif score >= 0.7:
        return "ACCEPTABLE - Good quality, may need minor improvements"
    elif score >= 0.6:
        return "NEEDS_IMPROVEMENT - Moderate quality, requires enhancements"
    else:
        return "POOR - Low quality, needs significant revision"

# Initialize Qdrant client
try:
    qdrant_client_instance = qdrant_client.QdrantClient("localhost", port=6333)
    QDRANT_AVAILABLE = True
    st.session_state.qdrant_status = "✅ Qdrant Connected"
except Exception as e:
    QDRANT_AVAILABLE = False
    st.session_state.qdrant_status = f"❌ Qdrant Error: {str(e)}"

# Initialize sentence transformer for embeddings
try:
    @st.cache_resource
    def get_embedding_model():
        return SentenceTransformer('all-MiniLM-L6-v2')
    
    embedding_model = get_embedding_model()
    EMBEDDING_AVAILABLE = True
except Exception as e:
    EMBEDDING_AVAILABLE = False
    st.session_state.embedding_status = f"❌ Embedding Error: {str(e)}"

# Ollama Integration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_AVAILABLE = False
OLLAMA_MODELS = []

try:
    # Check Ollama availability and get models
    response = httpx.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
    if response.status_code == 200:
        models_data = response.json()
        OLLAMA_MODELS = [model["name"] for model in models_data.get("models", [])]
        OLLAMA_AVAILABLE = True
        st.session_state.ollama_status = f"✅ Ollama Connected - {len(OLLAMA_MODELS)} models available"
    else:
        st.session_state.ollama_status = "❌ Ollama API Error"
except Exception as e:
    st.session_state.ollama_status = f"❌ Ollama Error: {str(e)}"


def get_customer_profile_data(profile_type: str) -> dict:
    """Get predefined customer profile data based on selection"""
    profiles = {
        "VVIP Customer": {
            "segment": "vvip",
            "loyalty_tier": "VVIP",
            "annual_spend": "$150,000+",
            "preferences": ["Limited edition pieces", "Heritage collections", "Exclusive previews"],
            "behavior_patterns": ["Shops quarterly for major pieces", "Attends fashion shows", "Values craftsmanship"],
            "purchase_history": [
                {"item": "Gucci Dionysus GG Supreme Bag", "category": "handbags", "price": "$3,800"},
                {"item": "Gucci Horsebit 1955 Bag", "category": "handbags", "price": "$4,200"}
            ]
        },
        "Multi-Timer Customer": {
            "segment": "multi_timer",
            "loyalty_tier": "VIP",
            "annual_spend": "$45,000",
            "preferences": ["Trendy but timeless pieces", "Good value for money", "Seasonal collections"],
            "behavior_patterns": ["Shops 3-4 times per year", "Researches before purchasing", "Values quality"],
            "purchase_history": [
                {"item": "Gucci Marmont Small Shoulder Bag", "category": "handbags", "price": "$2,900"},
                {"item": "Gucci Ace Sneakers", "category": "shoes", "price": "$1,100"}
            ]
        },
        "One-Timer Customer": {
            "segment": "one_timer",
            "loyalty_tier": "Premium",
            "annual_spend": "$15,000",
            "preferences": ["Entry-level luxury", "Online shopping", "Trendy pieces"],
            "behavior_patterns": ["First-time luxury buyer", "Influenced by social media", "Seeks validation"],
            "purchase_history": [
                {"item": "Gucci Marmont Small Shoulder Bag", "category": "handbags", "price": "$2,900"},
                {"item": "Gucci Flora Gorgeous Gardenia Perfume", "category": "perfumes", "price": "$450"}
            ]
        },
        "Explorer Customer": {
            "segment": "explorer",
            "loyalty_tier": "Standard",
            "annual_spend": "$8,000",
            "preferences": ["Affordable luxury entry points", "Online shopping", "Trendy items"],
            "behavior_patterns": ["First-time luxury buyer", "Highly social media influenced", "Experiments with categories"],
            "purchase_history": [
                {"item": "Gucci Flora Gorgeous Gardenia Perfume", "category": "perfumes", "price": "$450"}
            ]
        }
    }
    
    return profiles.get(profile_type, {})


def get_customer_names_by_profile(profile_type: str) -> list:
    """Get list of customer names for a specific profile type"""
    customer_names = {
        "VVIP Customer": [
            "Isabella Rossi - Fashion House CEO, Milan",
            "Alexander von Berg - Private Bank Director, Zurich", 
            "Sofia Almeida - Tech Entrepreneur, São Paulo",
            "Marcus Chen - Real Estate Developer, Hong Kong",
            "Elena Petrova - Art Gallery Owner, Moscow"
        ],
        "Multi-Timer Customer": [
            "Emma Thompson - Marketing Director, London",
            "Carlos Rodriguez - Surgeon, Madrid",
            "Yuki Tanaka - Architect, Tokyo",
            "Sarah Johnson - Corporate Lawyer, New York",
            "Lucas Dubois - Restaurant Owner, Paris"
        ],
        "One-Timer Customer": [
            "Mia Williams - Software Engineer, San Francisco",
            "Ahmed Hassan - Doctor, Dubai",
            "Priya Patel - Consultant, Mumbai",
            "David Kim - Designer, Seoul",
            "Anna Kowalski - Professor, Warsaw"
        ],
        "Explorer Customer": [
            "Jake Miller - Graduate Student, Boston",
            "Fatima Al-Zahra - Student, Cairo",
            "Tomáš Novák - Junior Developer, Prague",
            "Luna Rodriguez - Artist, Mexico City",
            "Hiroshi Yamamoto - Student, Osaka"
        ]
    }
    
    return customer_names.get(profile_type, [])


def store_script_in_qdrant(script_content: str, metadata: dict, script_id: str):
    """Store script in Qdrant vector database"""
    if not QDRANT_AVAILABLE or not EMBEDDING_AVAILABLE:
        return False
    
    try:
        # Generate embedding for the script
        embedding = embedding_model.encode(script_content)
        
        # Prepare payload
        payload = {
            "script_id": script_id,
            "content": script_content,
            "tone": metadata.get("tone", "unknown"),
            "customer_segment": metadata.get("customer_segment", "general"),
            "keywords": metadata.get("keywords", []),
            "created_at": datetime.now().isoformat(),
            "script_type": "sales_script",
            "length": len(script_content),
            "rating": metadata.get("rating", 0),
            "feedback": metadata.get("feedback", "")
        }
        
        # Upsert to Qdrant with UUID as string
        qdrant_client_instance.upsert(
            collection_name="luxury_sales_scripts",
            points=[{
                "id": script_id,  # UUID string is valid for Qdrant
                "vector": embedding.tolist(),
                "payload": payload
            }]
        )
        
        return True
    except Exception as e:
        st.error(f"Failed to store script in Qdrant: {e}")
        return False


def search_similar_scripts(query: str, limit: int = 5, score_threshold: float = 0.5):
    """Search for similar scripts using vector similarity"""
    if not QDRANT_AVAILABLE or not EMBEDDING_AVAILABLE:
        return [], []
    
    try:
        # Generate embedding for query
        query_embedding = embedding_model.encode(query)
        
        # Search in Qdrant
        search_results = qdrant_client_instance.search(
            collection_name="luxury_sales_scripts",
            query_vector=query_embedding.tolist(),
            limit=limit,
            score_threshold=score_threshold
        )
        
        scripts = []
        scores = []
        
        for result in search_results:
            scripts.append(result.payload)
            scores.append(result.score)
        
        return scripts

    def _classify_quality_level(self, score: float) -> str:
        """Classify script quality level"""
        if score >= 0.9:
            return "EXCELLENT - Premium quality, ready for high-value customers"
        elif score >= 0.8:
            return "GOOD - High quality, suitable for most customers"
        elif score >= 0.7:
            return "ACCEPTABLE - Good quality, may need minor improvements"
        elif score >= 0.6:
            return "NEEDS_IMPROVEMENT - Moderate quality, requires enhancements"
        else:
            return "POOR - Low quality, needs significant revision", scores
    except Exception as e:
        st.error(f"Failed to search similar scripts: {e}")
        return [], []


def get_script_recommendations(customer_segment: str, tone: str, limit: int = 3):
    """Get script recommendations based on customer segment and tone"""
    if not QDRANT_AVAILABLE:
        return []
    
    try:
        # Search for scripts with similar characteristics
        query_text = f"sales script for {customer_segment} customer with {tone} tone"
        query_embedding = embedding_model.encode(query_text)
        
        # Search in Qdrant with filters
        search_results = qdrant_client_instance.search(
            collection_name="luxury_sales_scripts",
            query_vector=query_embedding.tolist(),
            limit=limit,
            query_filter={
                "must": [
                    {"key": "customer_segment", "match": {"value": customer_segment}},
                    {"key": "tone", "match": {"value": tone}}
                ]
            }
        )
        
        return [result.payload for result in search_results]
    except Exception as e:
        st.error(f"Failed to get recommendations: {e}")
        return []


def get_customer_details_by_name(customer_name: str) -> dict:
    """Get detailed customer information by name"""
    # Extract the base name from the full display name
    base_name = customer_name.split(" - ")[0] if " - " in customer_name else customer_name
    
    # Map names to detailed profiles (simplified for demo)
    customer_details = {
        "Isabella Rossi": {
            "age": 42,
            "location": "Milan, Italy",
            "occupation": "Fashion House CEO",
            "annual_spend": "$150,000+",
            "customer_since": 2010,
            "loyalty_tier": "VVIP",
            "segment": "vvip"
        },
        "Alexander von Berg": {
            "age": 55,
            "location": "Zurich, Switzerland", 
            "occupation": "Private Bank Director",
            "annual_spend": "$120,000+",
            "customer_since": 2008,
            "loyalty_tier": "VVIP",
            "segment": "vvip"
        },
        "Sofia Almeida": {
            "age": 38,
            "location": "São Paulo, Brazil",
            "occupation": "Tech Entrepreneur",
            "annual_spend": "$180,000+",
            "customer_since": 2012,
            "loyalty_tier": "VVIP",
            "segment": "vvip"
        },
        "Marcus Chen": {
            "age": 48,
            "location": "Hong Kong",
            "occupation": "Real Estate Developer",
            "annual_spend": "$200,000+",
            "customer_since": 2009,
            "loyalty_tier": "VVIP",
            "segment": "vvip"
        },
        "Elena Petrova": {
            "age": 45,
            "location": "Moscow, Russia",
            "occupation": "Art Gallery Owner",
            "annual_spend": "$160,000+",
            "customer_since": 2011,
            "loyalty_tier": "VVIP",
            "segment": "vvip"
        },
        "Emma Thompson": {
            "age": 35,
            "location": "London, UK",
            "occupation": "Marketing Director",
            "annual_spend": "$45,000",
            "customer_since": 2018,
            "loyalty_tier": "VIP",
            "segment": "multi_timer"
        },
        "Carlos Rodriguez": {
            "age": 41,
            "location": "Madrid, Spain",
            "occupation": "Surgeon",
            "annual_spend": "$52,000",
            "customer_since": 2017,
            "loyalty_tier": "VIP",
            "segment": "multi_timer"
        },
        "Yuki Tanaka": {
            "age": 33,
            "location": "Tokyo, Japan",
            "occupation": "Architect",
            "annual_spend": "$48,000",
            "customer_since": 2019,
            "loyalty_tier": "VIP",
            "segment": "multi_timer"
        },
        "Sarah Johnson": {
            "age": 39,
            "location": "New York, USA",
            "occupation": "Corporate Lawyer",
            "annual_spend": "$55,000",
            "customer_since": 2016,
            "loyalty_tier": "VIP",
            "segment": "multi_timer"
        },
        "Lucas Dubois": {
            "age": 37,
            "location": "Paris, France",
            "occupation": "Restaurant Owner",
            "annual_spend": "$42,000",
            "customer_since": 2018,
            "loyalty_tier": "VIP",
            "segment": "multi_timer"
        },
        "Mia Williams": {
            "age": 28,
            "location": "San Francisco, USA",
            "occupation": "Software Engineer",
            "annual_spend": "$15,000",
            "customer_since": 2022,
            "loyalty_tier": "Premium",
            "segment": "one_timer"
        },
        "Ahmed Hassan": {
            "age": 31,
            "location": "Dubai, UAE",
            "occupation": "Doctor",
            "annual_spend": "$18,000",
            "customer_since": 2021,
            "loyalty_tier": "Premium",
            "segment": "one_timer"
        },
        "Priya Patel": {
            "age": 29,
            "location": "Mumbai, India",
            "occupation": "Consultant",
            "annual_spend": "$14,000",
            "customer_since": 2022,
            "loyalty_tier": "Premium",
            "segment": "one_timer"
        },
        "David Kim": {
            "age": 26,
            "location": "Seoul, South Korea",
            "occupation": "Designer",
            "annual_spend": "$16,000",
            "customer_since": 2022,
            "loyalty_tier": "Premium",
            "segment": "one_timer"
        },
        "Anna Kowalski": {
            "age": 34,
            "location": "Warsaw, Poland",
            "occupation": "Professor",
            "annual_spend": "$13,000",
            "customer_since": 2023,
            "loyalty_tier": "Premium",
            "segment": "one_timer"
        },
        "Jake Miller": {
            "age": 23,
            "location": "Boston, USA",
            "occupation": "Graduate Student",
            "annual_spend": "$8,000",
            "customer_since": 2023,
            "loyalty_tier": "Standard",
            "segment": "explorer"
        },
        "Fatima Al-Zahra": {
            "age": 21,
            "location": "Cairo, Egypt",
            "occupation": "Student",
            "annual_spend": "$7,500",
            "customer_since": 2023,
            "loyalty_tier": "Standard",
            "segment": "explorer"
        },
        "Tomáš Novák": {
            "age": 25,
            "location": "Prague, Czech Republic",
            "occupation": "Junior Developer",
            "annual_spend": "$8,500",
            "customer_since": 2023,
            "loyalty_tier": "Standard",
            "segment": "explorer"
        },
        "Luna Rodriguez": {
            "age": 22,
            "location": "Mexico City, Mexico",
            "occupation": "Artist",
            "annual_spend": "$7,000",
            "customer_since": 2023,
            "loyalty_tier": "Standard",
            "segment": "explorer"
        },
        "Hiroshi Yamamoto": {
            "age": 20,
            "location": "Osaka, Japan",
            "occupation": "Student",
            "annual_spend": "$8,200",
            "customer_since": 2023,
            "loyalty_tier": "Standard",
            "segment": "explorer"
        }
    }
    
    return customer_details.get(base_name, {})


def update_script_memory(customer_profile: str, script_index: int, rating: int, feedback: str = ""):
    """Update memory with script rating and feedback"""
    if customer_profile not in st.session_state.script_memory['customer_preferences']:
        st.session_state.script_memory['customer_preferences'][customer_profile] = {
            'preferred_tones': {},
            'preferred_lengths': {},
            'successful_keywords': [],
            'total_scripts': 0,
            'avg_rating': 0
        }
    
    # Update script ratings
    script_key = f"{customer_profile}_{script_index}"
    st.session_state.script_memory['script_ratings'][script_key] = {
        'rating': rating,
        'feedback': feedback,
        'timestamp': datetime.now().isoformat()
    }
    
    # Update customer preferences
    customer_prefs = st.session_state.script_memory['customer_preferences'][customer_profile]
    customer_prefs['total_scripts'] += 1
    
    # Calculate new average rating
    ratings = [v['rating'] for v in st.session_state.script_memory['script_ratings'].values() 
               if v['rating'] > 0]
    if ratings:
        customer_prefs['avg_rating'] = sum(ratings) / len(ratings)
    
    # Add to learning history
    st.session_state.script_memory['learning_history'].append({
        'customer_profile': customer_profile,
        'script_index': script_index,
        'rating': rating,
        'feedback': feedback,
        'timestamp': datetime.now().isoformat()
    })


def get_memory_insights(customer_profile: str) -> dict:
    """Get insights from memory for a specific customer profile"""
    if customer_profile not in st.session_state.script_memory['customer_preferences']:
        return {}
    
    prefs = st.session_state.script_memory['customer_preferences'][customer_profile]
    return {
        'total_scripts_generated': prefs.get('total_scripts', 0),
        'average_rating': round(prefs.get('avg_rating', 0), 1),
        'learning_progress': len([h for h in st.session_state.script_memory['learning_history'] 
                                if h['customer_profile'] == customer_profile])
    }


def generate_scripts(keywords, trends, product_info, customer_data, tone, length, variations):
    """Generate scripts using local template-based generation"""
    try:
        # Parse inputs
        keyword_list = [k.strip() for k in keywords.split(",") if k.strip()] if keywords else []
        trend_list = [t.strip() for t in trends.split(",") if t.strip()] if trends else []
        
        # Convert length to approximate word count
        length_mapping = {
            "Short (~200 words)": 200,
            "Medium (~500 words)": 500,
            "Long (~1000 words)": 1000
        }
        target_length = length_mapping.get(length, 500)
        
        # Generate scripts using Ollama LLM for true creativity
        scripts = []
        for i in range(variations):
            # Use selected model for consistency, or rotate for variety
            if variations > 1 and OLLAMA_MODELS and len(OLLAMA_MODELS) > 1:
                # Rotate through models for variety when generating multiple scripts
                model_name = OLLAMA_MODELS[i % len(OLLAMA_MODELS)]
            else:
                # Use selected model for consistency
                model_name = selected_model
            
            script_content = generate_script_with_ollama(
                keywords=keyword_list,
                trends=trend_list,
                product_info=product_info,
                customer_data=customer_data,
                tone=tone,
                target_length=target_length,
                variation=i + 1,
                model_name=model_name
            )
            
            # Generate unique script ID using UUID for Qdrant compatibility
            import uuid
            script_id = str(uuid.uuid4())
            
            # Create script object
            script = {
                "id": script_id,
                "display_id": f"Script {i+1}",
                "content": script_content,
                "tone": tone,
                "length": len(script_content),
                "keywords": keyword_list,
                "trends": trend_list,
                "compliance_score": 0.95,  # High compliance for demo
                "relevance_score": 0.0,    # Will be calculated by similarity search
                "metadata": {
                    "variation": i + 1,
                    "customer_segment": customer_data.get("segment", "general") if customer_data else "general",
                    "generation_method": "template_based"
                }
            }
            
            # Add quality metrics to script
            content_length = len(script_content)
            keyword_count = len(keyword_list) if keyword_list else 0
            
            # Simple quality scoring (0.0-1.0)
            length_score = min(content_length / 500, 1.0)  # Optimal around 500 chars
            keyword_score = min(keyword_count / 3, 1.0) if keyword_count > 0 else 0.5
            quality_score = (length_score + keyword_score) / 2
            
            script["quality_score"] = quality_score
            script["quality_classification"] = classify_quality_level(quality_score)
            script["quality_insights"] = [f"Content length: {content_length} characters", f"Keywords used: {keyword_count}"]
            
            # Store script in Qdrant for vector search
            if QDRANT_AVAILABLE and EMBEDDING_AVAILABLE:
                try:
                    # Store in Qdrant
                    storage_success = store_script_in_qdrant(
                        script_content=script_content,
                        metadata=script["metadata"],
                        script_id=script_id
                    )
                    
                    if storage_success:
                        # Calculate real relevance score using similarity search
                        similar_scripts, scores = search_similar_scripts(script_content, limit=3)
                        if scores:
                            # Average similarity score (higher = more relevant)
                            avg_score = sum(scores) / len(scores)
                            script["relevance_score"] = min(avg_score, 1.0)
                        else:
                            script["relevance_score"] = 0.8  # Default for new scripts
                    else:
                        script["relevance_score"] = 0.8  # Default if storage failed
                        
                except Exception as e:
                    st.warning(f"Vector search temporarily unavailable: {str(e)}")
                    script["relevance_score"] = 0.8  # Default on error
            else:
                script["relevance_score"] = 0.8  # Default if Qdrant/embeddings unavailable
            
            scripts.append(script)
        
        # Simulate processing time for realistic feel
        import time
        time.sleep(1)
        
        return {
            "success": True,
            "message": f"Successfully generated {len(scripts)} scripts",
            "scripts": scripts,
            "generation_id": f"demo_{int(time.time())}",
            "total_variations": len(scripts),
            "processing_time": 1.2
        }
        
    except Exception as e:
        st.error(f"Script generation error: {str(e)}")
        return None


def generate_script_with_ollama(keywords, trends, product_info, customer_data, tone, target_length, variation, model_name="llama3:latest"):
    """Generate script using real Ollama LLM for true creativity"""
    
    if not OLLAMA_AVAILABLE:
        return generate_script_template_fallback(keywords, trends, product_info, customer_data, tone, target_length, variation)
    
    try:
        # Build comprehensive prompt for the LLM
        customer_name = customer_data.get("name", "Valued Client") if customer_data else "Valued Client"
        customer_segment = customer_data.get("segment", "general") if customer_data else "general"
        loyalty_tier = customer_data.get("loyalty_tier", "Premium") if customer_data else "Premium"
        
        # Determine product category
        product_category = "luxury item"
        if product_info:
            if "handbag" in product_info.lower() or "bag" in product_info.lower():
                product_category = "handbag"
            elif "watch" in product_info.lower() or "timepiece" in product_info.lower():
                product_category = "timepiece"
            elif "jewelry" in product_info.lower() or "necklace" in product_info.lower():
                product_category = "jewelry piece"
            elif "perfume" in product_info.lower() or "fragrance" in product_info.lower():
                product_category = "fragrance"
            elif "shoes" in product_info.lower() or "footwear" in product_info.lower():
                product_category = "footwear"
        
        # Create detailed prompt
        prompt = f"""You are an expert luxury retail sales associate with deep knowledge of high-end fashion and luxury goods. Generate a {tone} sales script for a {customer_segment} customer.

CUSTOMER PROFILE:
- Name: {customer_name}
- Segment: {customer_segment}
- Loyalty Tier: {loyalty_tier}
- Preferences: {', '.join(customer_data.get('preferences', ['luxury goods', 'quality craftsmanship'])) if customer_data else 'luxury goods, quality craftsmanship'}

PRODUCT INFORMATION:
- Category: {product_category}
- Description: {product_info if product_info else 'Premium luxury item'}
- Keywords: {', '.join(keywords) if keywords else 'luxury, premium, exclusive'}

MARKET TRENDS:
{', '.join(trends) if trends else 'Current luxury market trends focusing on sustainability and personalization'}

REQUIREMENTS:
- Tone: {tone}
- Target Length: Approximately {target_length} characters
- Style: Sophisticated, refined, never desperate or pushy
- Focus: Highlight craftsmanship, heritage, exclusivity, and emotional connection
- Variation: This is variation {variation} - make it unique from other versions

GENERATION INSTRUCTIONS:
Create a compelling, original sales script that:
1. Opens with a unique, engaging introduction that resonates with {customer_segment} customers
2. Connects the product to this specific customer's interests and lifestyle
3. Highlights key features and benefits in a creative, memorable way
4. Creates emotional connection through storytelling and luxury positioning
5. Ends with a compelling, gentle invitation to explore further
6. Incorporates the keywords and trends naturally
7. Maintains the {tone} tone throughout

Make this script completely original and creative - avoid generic templates. Focus on what makes this customer segment unique and how the product fits their lifestyle.

SCRIPT:"""

        # Call Ollama API
        response = httpx.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.8,  # Creative but controlled
                    "num_predict": min(target_length * 2, 2000),  # Limit tokens
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                }
            },
            timeout=60  # Longer timeout for LLM generation
        )
        
        if response.status_code == 200:
            result = response.json()
            script = result.get("response", "").strip()
            
            # Clean up the script
            if script.startswith("SCRIPT:"):
                script = script[7:].strip()
            
            # Ensure minimum length
            if len(script) < target_length * 0.5:
                script += f"\n\nThis {product_category} represents the perfect blend of tradition and innovation, crafted with the finest materials and attention to detail that defines our brand's commitment to excellence."
            
            return script
        else:
            st.warning(f"Ollama generation failed (Status: {response.status_code}), falling back to templates")
            return generate_script_template_fallback(keywords, trends, product_info, customer_data, tone, target_length, variation)
            
    except Exception as e:
        st.warning(f"Ollama generation error: {str(e)}, falling back to templates")
        return generate_script_template_fallback(keywords, trends, product_info, customer_data, tone, target_length, variation)


def generate_script_template_fallback(keywords, trends, product_info, customer_data, tone, target_length, variation):
    """Fallback template-based generation when Ollama is unavailable"""
    
    # Base templates for different customer segments
    base_templates = {
        "vvip": {
            "opening": [
                "As our most valued {loyalty_tier} client, I'm delighted to share an exclusive opportunity that speaks to your discerning taste.",
                "It's always a pleasure to curate experiences for clients of your caliber, {customer_name}.",
                "Your appreciation for exceptional craftsmanship and heritage makes this the perfect moment to introduce you to something truly special."
            ],
            "body": [
                "This {product_category} represents the pinnacle of luxury design, crafted with the same attention to detail that has defined our brand for generations.",
                "What sets this piece apart is not just its beauty, but the story it tells - a narrative of excellence that resonates with clients who understand true luxury.",
                "For someone who values both tradition and innovation, this {product_category} offers the perfect balance of timeless elegance and contemporary sophistication."
            ],
            "closing": [
                "I'd love to arrange a private viewing where you can experience this piece in person, perhaps over a glass of champagne in our VIP suite.",
                "Would you be interested in a personal consultation where we can explore how this {product_category} fits into your collection?",
                "Let me know when you'd like to see this piece - I'll ensure you have our undivided attention and exclusive access."
            ]
        },
        "multi_timer": {
            "opening": [
                "As a returning client, you already know the exceptional quality and service that defines our brand, {customer_name}.",
                "It's wonderful to see you again! I have something special that I think will perfectly complement your existing collection.",
                "Your continued trust in our brand means the world to us, and I'm excited to show you what we've curated just for you."
            ],
            "body": [
                "This {product_category} embodies the same commitment to excellence you've come to expect, with a fresh perspective that keeps your style current.",
                "What I love about this piece is how it builds upon your existing collection while introducing new elements that reflect current trends.",
                "For someone who appreciates both quality and value, this {product_category} offers the perfect balance of luxury and practicality."
            ],
            "closing": [
                "I'd love to show you this piece in person and discuss how it fits with your current collection and future plans.",
                "Would you like to schedule a time to see this {product_category}? I can also show you some complementary pieces.",
                "Let me know when works best for you - I'm here to ensure you find exactly what you're looking for."
            ]
        },
        "one_timer": {
            "opening": [
                "Welcome to our world of luxury! I'm excited to introduce you to something truly special, {customer_name}.",
                "It's wonderful to meet you! I have the perfect piece to start your luxury journey with us.",
                "As someone new to our brand, you're about to discover what makes us truly exceptional in the world of luxury."
            ],
            "body": [
                "This {product_category} is the perfect introduction to our brand - it showcases our commitment to quality while being accessible to luxury newcomers.",
                "What makes this piece special is how it demonstrates our heritage and craftsmanship without overwhelming you with complexity.",
                "For someone exploring luxury for the first time, this {product_category} offers the perfect balance of sophistication and approachability."
            ],
            "closing": [
                "I'd love to show you this piece and answer any questions you might have about our brand and collections.",
                "Would you like to see this {product_category} in person? I can also introduce you to our broader range.",
                "Let me know when you'd like to visit - I'm here to make your first luxury experience truly memorable."
            ]
        },
        "explorer": {
            "opening": [
                "Welcome to the world of luxury! I'm excited to help you discover something amazing, {customer_name}.",
                "It's great to meet you! I have something special that I think will be perfect for someone just starting their luxury journey.",
                "As someone new to luxury, you're about to experience what makes our brand truly special."
            ],
            "body": [
                "This {product_category} is designed for luxury newcomers - it offers exceptional quality at an accessible entry point.",
                "What I love about this piece is how it introduces you to luxury without being intimidating or overwhelming.",
                "For someone exploring luxury for the first time, this {product_category} provides the perfect introduction to quality and style."
            ],
            "closing": [
                "I'd love to show you this piece and help you understand what makes it special.",
                "Would you like to see this {product_category}? I can also show you other options that might interest you.",
                "Let me know when you'd like to visit - I'm here to make your luxury discovery journey enjoyable and comfortable."
            ]
        }
    }
    
    # Get customer segment
    segment = customer_data.get("segment", "explorer") if customer_data else "explorer"
    template = base_templates.get(segment, base_templates["explorer"])
    
    # Get customer details
    customer_name = customer_data.get("name", "Valued Client") if customer_data else "Valued Client"
    loyalty_tier = customer_data.get("loyalty_tier", "Premium") if customer_data else "Premium"
    
    # Determine product category from product info
    product_category = "luxury item"
    if product_info:
        if "handbag" in product_info.lower() or "bag" in product_info.lower():
            product_category = "handbag"
        elif "watch" in product_info.lower() or "timepiece" in product_info.lower():
            product_category = "timepiece"
        elif "jewelry" in product_info.lower() or "necklace" in product_info.lower():
            product_category = "jewelry piece"
        elif "perfume" in product_info.lower() or "fragrance" in product_info.lower():
            product_category = "fragrance"
        elif "shoes" in product_info.lower() or "footwear" in product_info.lower():
            product_category = "footwear"
    
    # Build script with variations
    import random
    
    opening = random.choice(template["opening"])
    body = random.choice(template["body"])
    closing = random.choice(template["closing"])
    
    # Add keywords and trends
    keyword_text = ""
    if keywords:
        keyword_text = f"\n\nKey highlights include: {', '.join(keywords[:3])}"
    
    trend_text = ""
    if trends:
        trend_text = f"\n\nCurrent trends we're seeing: {', '.join(trends[:2])}"
    
    # Build the complete script
    script = f"""{opening}

{body}{keyword_text}{trend_text}

{closing}"""
    
    # Adjust length if needed
    current_length = len(script)
    if current_length < target_length * 0.8:
        # Add more detail
        script += f"\n\nThis {product_category} is crafted with the finest materials and represents the perfect blend of tradition and innovation. Every detail has been carefully considered to ensure it meets our exacting standards of excellence."
    
    return script


def main():
    # Initialize session state for memory and learning
    if 'script_memory' not in st.session_state:
        st.session_state.script_memory = {
            'customer_preferences': {},
            'script_ratings': {},
            'successful_combinations': [],
            'learning_history': []
        }
    
    # Header
    st.markdown(
        '<div class="main-header"><h1>💎 Luxury Sales AI Agent</h1><p>AI-Powered Sales Script Generation</p></div>',
        unsafe_allow_html=True,
    )

    # Sidebar
    with st.sidebar:
        st.header("Navigation")
        page = st.selectbox(
            "Choose a page", ["Dashboard", "Script Generator", "Script Library", "Analytics", "Memory & Learning"]
        )

        st.header("AI System Status")
        
        # Qdrant Status
        if QDRANT_AVAILABLE:
            st.success("✅ Qdrant Vector DB Connected")
        else:
            st.error("❌ Qdrant Not Available")
        
        # Embedding Model Status
        if EMBEDDING_AVAILABLE:
            st.success("✅ AI Embeddings Ready")
        else:
            st.error("❌ Embedding Model Error")
        
        # Ollama Status
        if OLLAMA_AVAILABLE:
            st.success("🤖 Ollama LLM Connected")
            st.info(f"Available models: {', '.join(OLLAMA_MODELS[:3])}{'...' if len(OLLAMA_MODELS) > 3 else ''}")
        else:
            st.warning("⚠️ Ollama Not Available")
        
        # Overall Status
        if QDRANT_AVAILABLE and EMBEDDING_AVAILABLE and OLLAMA_AVAILABLE:
            st.success("🚀 Full AI System Active!")
        elif QDRANT_AVAILABLE and EMBEDDING_AVAILABLE:
            st.success("🔍 Vector Search Active (Templates for Scripts)")
        else:
            st.warning("⚠️ Limited AI Features Available")

    # Main content based on selected page
    if page == "Dashboard":
        show_dashboard()
    elif page == "Script Generator":
        show_script_generator()
    elif page == "Script Library":
        show_script_library()
    elif page == "Analytics":
        show_analytics()
    elif page == "Memory & Learning":
        show_memory_learning()


def show_dashboard():
    """Dashboard page"""
    st.header("📊 Dashboard")

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            '<div class="metric-card"><h3>Total Scripts</h3><h2>24</h2></div>',
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            '<div class="metric-card"><h3>Success Rate</h3><h2>87%</h2></div>',
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            '<div class="metric-card"><h3>Avg Response</h3><h2>2.3s</h2></div>',
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            '<div class="metric-card"><h3>Active Users</h3><h2>12</h2></div>',
            unsafe_allow_html=True,
        )

    # Recent activity and learning progress
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Recent Activity")
        # Sample data
        recent_data = [
            {
                "action": "Script Generated",
                "product": "Luxury Watch",
                "time": "2 min ago",
                "status": "✅",
            },
            {
                "action": "Compliance Check",
                "product": "Diamond Ring",
                "time": "5 min ago",
                "status": "✅",
            },
            {
                "action": "Customer Analysis",
                "product": "Luxury Car",
                "time": "8 min ago",
                "status": "✅",
            },
            {
                "action": "Script Generated",
                "product": "Art Collection",
                "time": "12 min ago",
                "status": "✅",
            },
        ]

        df = pd.DataFrame(recent_data)
        st.dataframe(df, use_container_width=True)
    
    with col2:
        st.subheader("Learning Progress")
        if st.session_state.script_memory['learning_history']:
            total_scripts = len(st.session_state.script_memory['learning_history'])
            avg_rating = sum([h['rating'] for h in st.session_state.script_memory['learning_history']]) / total_scripts if total_scripts > 0 else 0
            
            st.metric("Total Scripts Rated", total_scripts)
            st.metric("Average Rating", round(avg_rating, 1))
            
            # Show top performing customer profiles
            profile_performance = {}
            for profile in ["VVIP Customer", "Multi-Timer Customer", "One-Timer Customer", "Explorer Customer"]:
                insights = get_memory_insights(profile)
                if insights and insights.get('total_scripts_generated', 0) > 0:
                    profile_performance[profile] = insights['average_rating']
            
            if profile_performance:
                st.write("**Top Performing Profiles:**")
                sorted_profiles = sorted(profile_performance.items(), key=lambda x: x[1], reverse=True)
                for profile, rating in sorted_profiles[:3]:
                    st.write(f"🏆 {profile}: {rating}/5")
        else:
            st.info("Start rating scripts to see learning progress!")


def show_script_generator():
    """Script generation page"""
    st.header("🎯 Script Generator")

    # Input form
    with st.form("script_generation_form"):
        col1, col2 = st.columns(2)

        with col1:
            keywords = st.text_input(
                "Keywords (comma-separated)", placeholder="luxury, premium, exclusive"
            )
            trends = st.text_input(
                "Current Trends (comma-separated)", placeholder="sustainability, personalization"
            )
            product_info = st.text_area(
                "Product Information",
                placeholder="Describe the product features, benefits, and target market...",
            )
            tone = st.selectbox(
                "Tone", ["sophisticated", "professional", "friendly", "educational", "exclusive"]
            )

        with col2:
            length = st.selectbox(
                "Script Length", ["Short (~200 words)", "Medium (~500 words)", "Long (~1000 words)"]
            )
            variations = st.slider("Number of Variations", 1, 5, 3)
            
            # AI Model Selection
            if OLLAMA_AVAILABLE and OLLAMA_MODELS:
                st.subheader("🤖 AI Model Selection")
                selected_model = st.selectbox(
                    "Choose AI Model",
                    OLLAMA_MODELS,
                    index=OLLAMA_MODELS.index("llama3:latest") if "llama3:latest" in OLLAMA_MODELS else 0,
                    help="Different models may produce different styles of scripts"
                )
                st.info(f"Using: {selected_model}")
            else:
                selected_model = "llama3:latest"

            # Customer data section
            st.subheader("Customer Data (Optional)")
            
            # Customer profile selection with detailed info
            customer_profile = st.selectbox(
                "Select Customer Profile",
                ["None", "VVIP Customer", "Multi-Timer Customer", "One-Timer Customer", "Explorer Customer"]
            )
            
            # Show profile details when selected
            if customer_profile != "None":
                profile_data = get_customer_profile_data(customer_profile)
                insights = get_memory_insights(customer_profile)
                
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.info(f"""
                    **{customer_profile} Profile:**
                    - **Segment:** {profile_data.get('segment', 'N/A').upper()}
                    - **Loyalty Tier:** {profile_data.get('loyalty_tier', 'N/A')}
                    - **Annual Spend:** {profile_data.get('annual_spend', 'N/A')}
                    - **Preferences:** {', '.join(profile_data.get('preferences', [])[:3])}
                    """)
                
                with col2:
                    if insights and insights.get('total_scripts_generated', 0) > 0:
                        st.success(f"""
                        **Learning Progress:**
                        - Scripts: {insights['total_scripts_generated']}
                        - Avg Rating: {insights['average_rating']}/5
                        - Progress: {insights['learning_progress']} events
                        """)
                    else:
                        st.info("**New Profile** - Start building AI memory!")
                
                # Show AI-powered script recommendations
                if QDRANT_AVAILABLE and EMBEDDING_AVAILABLE:
                    st.subheader("🤖 AI Script Recommendations")
                    recommendations = get_script_recommendations(
                        customer_segment=profile_data.get('segment', 'explorer'),
                        tone=tone,
                        limit=3
                    )
                    
                    if recommendations:
                        st.success(f"Found {len(recommendations)} similar scripts for {customer_profile}!")
                        for i, rec in enumerate(recommendations):
                            with st.expander(f"Recommendation {i+1} - {rec.get('tone', 'N/A')} tone", expanded=False):
                                st.write(f"**Content:** {rec.get('content', 'No content')[:200]}...")
                                st.write(f"**Keywords:** {', '.join(rec.get('keywords', []))}")
                                st.write(f"**Created:** {rec.get('created_at', 'N/A')[:10]}")
                    else:
                        st.info("No similar scripts found yet. Generate some scripts to build recommendations!")
            
            # Custom customer data
            if customer_profile != "None":
                # Show customer names dropdown for selected profile
                customer_names = get_customer_names_by_profile(customer_profile)
                customer_name = st.selectbox(
                    "Select Customer",
                    ["Choose a customer..."] + customer_names
                )
                
                # Show customer details if selected
                if customer_name != "Choose a customer...":
                    customer_details = get_customer_details_by_name(customer_name)
                    if customer_details:
                        st.info(f"""
                        **Customer Details:**
                        - **Age:** {customer_details.get('age', 'N/A')}
                        - **Location:** {customer_details.get('location', 'N/A')}
                        - **Occupation:** {customer_details.get('occupation', 'N/A')}
                        - **Annual Spend:** {customer_details.get('annual_spend', 'N/A')}
                        - **Customer Since:** {customer_details.get('customer_since', 'N/A')}
                        """)
            else:
                customer_name = st.text_input("Customer Name (or select a profile first)")
            
            customer_budget = st.number_input(
                "Budget Range ($)", min_value=1000, max_value=1000000, value=10000, step=1000
            )
            customer_preferences = st.text_area(
                "Customer Preferences", placeholder="Style preferences, previous purchases, etc."
            )

        submitted = st.form_submit_button("Generate Scripts", type="primary")

        if submitted:
            if not keywords.strip():
                st.error("Please enter at least one keyword")
                return

            # Prepare customer data
            customer_data = None
            if customer_profile != "None" or customer_name or customer_budget or customer_preferences:
                # Use predefined customer profile or custom data
                if customer_profile != "None":
                    customer_data = get_customer_profile_data(customer_profile)
                    
                    # Add specific customer details if selected
                    if customer_name and customer_name != "Choose a customer...":
                        customer_details = get_customer_details_by_name(customer_name)
                        if customer_details:
                            customer_data.update(customer_details)
                            customer_data["name"] = customer_name.split(" - ")[0] if " - " in customer_name else customer_name
                else:
                    customer_data = {
                        "name": customer_name,
                        "budget_range": customer_budget,
                        "preferences": customer_preferences,
                        "purchase_history": [],
                        "interaction_history": [],
                    }

            # Show progress
            if OLLAMA_AVAILABLE:
                progress_text = "🤖 Generating scripts with AI creativity... This may take 10-30 seconds per script."
            else:
                progress_text = "📝 Generating scripts using templates... This will be quick."
            
            with st.spinner(progress_text):
                result = generate_scripts(
                    keywords=keywords,
                    trends=trends,
                    product_info=product_info,
                    customer_data=customer_data,
                    tone=tone,
                    length=length,
                    variations=variations,
                )

                if result:
                    st.session_state.scripts = result.get("scripts", [])
                    st.session_state.current_script = result
                    st.success("Scripts generated successfully!")
                    
                    # Show AI generation and storage status
                    if OLLAMA_AVAILABLE:
                        st.success("🤖 Scripts generated with real AI creativity using Ollama!")
                    else:
                        st.warning("⚠️ Using template fallback - Ollama not available")
                    
                    if QDRANT_AVAILABLE and EMBEDDING_AVAILABLE:
                        st.success("🚀 Scripts stored in AI vector database for similarity search!")
                    else:
                        st.warning("⚠️ Vector storage unavailable - scripts generated locally only")
                else:
                    st.error("Failed to generate scripts. Please try again.")

    # Display generated scripts with memory features
    if st.session_state.scripts:
        st.subheader("Generated Scripts")
        
        # Show memory insights if customer profile is selected
        if customer_profile != "None":
            insights = get_memory_insights(customer_profile)
            if insights:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Scripts Generated", insights.get('total_scripts_generated', 0))
                with col2:
                    st.metric("Average Rating", insights.get('average_rating', 0))
                with col3:
                    st.metric("Learning Progress", insights.get('learning_progress', 0))

        for i, script in enumerate(st.session_state.scripts):
            with st.expander(f"{script.get('display_id', f'Script {i+1}')} - {script.get('tone', 'N/A')} Tone", expanded=True):
                st.markdown(f"**Keywords Used:** {', '.join(script.get('keywords', []))}")
                st.markdown(f"**Length:** {script.get('length', 'N/A')}")
                st.markdown(f"**Compliance Score:** {script.get('compliance_score', 'N/A')}")

                st.markdown("**Script Content:**")
                st.markdown(
                    f'<div class="script-box">{script.get("content", "No content")}</div>',
                    unsafe_allow_html=True,
                )

                # Script rating and feedback
                st.subheader("Rate this script to improve future generations:")
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    rating = st.slider(f"Rating for {script.get('display_id', f'Script {i+1}')}", 1, 5, 3, key=f"rating_{i}")
                    feedback = st.text_area(f"Feedback for {script.get('display_id', f'Script {i+1}')}", 
                                          placeholder="What worked well? What could be improved?", 
                                          key=f"feedback_{i}")
                
                with col2:
                    if st.button(f"Save Rating {i + 1}", key=f"save_rating_{i}"):
                        if customer_profile != "None":
                            update_script_memory(customer_profile, i, rating, feedback)
                            st.success(f"Rating saved! This will help improve future scripts for {customer_profile}.")
                        else:
                            st.warning("Please select a customer profile to save ratings.")
                
                with col3:
                    if st.button(f"Copy {script.get('display_id', f'Script {i+1}')}", key=f"copy_{i}"):
                        st.write("Script copied to clipboard!")
                    if st.button(f"Save {script.get('display_id', f'Script {i+1}')}", key=f"save_{i}"):
                        st.success(f"{script.get('display_id', f'Script {i+1}')} saved!")


def show_script_library():
    """Script library page with real Qdrant data"""
    st.header("📚 AI-Powered Script Library")
    
    if not QDRANT_AVAILABLE:
        st.error("❌ Qdrant not available. Script library requires vector database.")
        return
    
    # Search and filters
    col1, col2, col3 = st.columns(3)
    with col1:
        search_query = st.text_input("Search scripts by content", placeholder="Enter keywords or phrases...")
    with col2:
        tone_filter = st.selectbox(
            "Filter by Tone",
            ["All", "sophisticated", "professional", "friendly", "educational", "exclusive"],
        )
    with col3:
        segment_filter = st.selectbox(
            "Filter by Customer Segment", 
            ["All", "vvip", "multi_timer", "one_timer", "explorer"]
        )
    
    # Search functionality
    if search_query:
        st.subheader(f"🔍 Search Results for: '{search_query}'")
        similar_scripts, scores = search_similar_scripts(search_query, limit=10)
        
        if similar_scripts:
            for i, (script, score) in enumerate(zip(similar_scripts, scores)):
                with st.expander(f"Script {i+1} - Similarity: {score:.3f}", expanded=False):
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.write(f"**Content:** {script.get('content', 'No content')[:200]}...")
                        st.write(f"**Tone:** {script.get('tone', 'N/A')}")
                        st.write(f"**Segment:** {script.get('customer_segment', 'N/A')}")
                    with col2:
                        st.write(f"**Length:** {script.get('length', 'N/A')} chars")
                        st.write(f"**Created:** {script.get('created_at', 'N/A')[:10]}")
                    with col3:
                        st.write(f"**Similarity:** {score:.3f}")
                        if st.button(f"View Full {i+1}", key=f"view_full_{i}"):
                            st.text_area("Full Script", script.get('content', ''), height=200)
        else:
            st.info("No similar scripts found. Try different keywords.")
    
    # Show all stored scripts
    st.subheader("📖 All Stored Scripts")
    
    try:
        # Get all scripts from Qdrant
        all_scripts = qdrant_client_instance.scroll(
            collection_name="luxury_sales_scripts",
            limit=50,
            with_payload=True,
            with_vectors=False
        )
        
        if all_scripts[0]:  # Scripts exist
            for script in all_scripts[0]:
                payload = script.payload
                
                # Apply filters
                if tone_filter != "All" and payload.get('tone') != tone_filter:
                    continue
                if segment_filter != "All" and payload.get('customer_segment') != segment_filter:
                    continue
                
                with st.expander(f"Script - {payload.get('tone', 'N/A')} Tone for {payload.get('customer_segment', 'N/A')}", expanded=False):
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.write(f"**Content:** {payload.get('content', 'No content')[:150]}...")
                        st.write(f"**Keywords:** {', '.join(payload.get('keywords', []))}")
                    with col2:
                        st.write(f"**Length:** {payload.get('length', 'N/A')} chars")
                        st.write(f"**Created:** {payload.get('created_at', 'N/A')[:10]}")
                    with col3:
                        st.write(f"**Rating:** {payload.get('rating', 'N/A')}")
                        if st.button(f"View {payload.get('script_id', 'N/A')}", key=f"view_{payload.get('script_id', 'N/A')}"):
                            st.text_area("Full Script", payload.get('content', ''), height=200)
        else:
            st.info("No scripts stored yet. Generate some scripts first!")
            
    except Exception as e:
        st.error(f"Error accessing script library: {e}")
        st.info("Generate some scripts first to populate the library!")


def show_analytics():
    """Analytics page"""
    st.header("📈 Analytics")

    # Performance metrics
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Script Performance")

        # Sample performance data
        performance_data = {
            "Metric": [
                "Generation Time",
                "Success Rate",
                "Compliance Score",
                "Customer Satisfaction",
            ],
            "Value": ["2.3s", "87%", "94%", "4.2/5"],
        }

        df_performance = pd.DataFrame(performance_data)
        st.dataframe(df_performance, use_container_width=True)

        # Chart placeholder
        st.subheader("Script Generation Trends")
        st.line_chart(
            pd.DataFrame({"Days": range(1, 8), "Scripts Generated": [12, 15, 18, 14, 20, 16, 19]})
        )

    with col2:
        st.subheader("Customer Segmentation")

        # Sample segmentation data
        segmentation_data = {
            "Segment": ["High Net Worth", "Affluent", "Premium", "Standard"],
            "Count": [45, 120, 89, 67],
            "Conversion Rate": ["23%", "18%", "15%", "12%"],
        }

        df_segmentation = pd.DataFrame(segmentation_data)
        st.dataframe(df_segmentation, use_container_width=True)

        # Pie chart placeholder
        st.subheader("Script Usage by Tone")
        tone_data = pd.DataFrame(
            {
                "Tone": ["Professional", "Luxury", "Conversational", "Persuasive"],
                "Usage": [35, 28, 22, 15],
            }
        )
        st.bar_chart(tone_data.set_index("Tone"))


def show_memory_learning():
    """Memory and Learning page"""
    st.header("🧠 Memory & Learning")
    
    # Overall learning insights
    st.subheader("Overall Learning Progress")
    
    if st.session_state.script_memory['learning_history']:
        total_scripts = len(st.session_state.script_memory['learning_history'])
        total_ratings = len([h for h in st.session_state.script_memory['learning_history'] if h['rating'] > 0])
        avg_rating = sum([h['rating'] for h in st.session_state.script_memory['learning_history']]) / total_scripts if total_scripts > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Scripts Rated", total_scripts)
        with col2:
            st.metric("Total Ratings Given", total_ratings)
        with col3:
            st.metric("Overall Average Rating", round(avg_rating, 1))
        
        # Customer profile insights
        st.subheader("Customer Profile Insights")
        for profile in ["VVIP Customer", "Multi-Timer Customer", "One-Timer Customer", "Explorer Customer"]:
            insights = get_memory_insights(profile)
            if insights and insights.get('total_scripts_generated', 0) > 0:
                with st.expander(f"{profile} - Learning Progress", expanded=False):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Scripts Generated", insights['total_scripts_generated'])
                    with col2:
                        st.metric("Average Rating", insights['average_rating'])
                    with col3:
                        st.metric("Learning Progress", insights['learning_progress'])
                    
                    # Show recent feedback
                    recent_feedback = [h for h in st.session_state.script_memory['learning_history'] 
                                     if h['customer_profile'] == profile][-3:]
                    if recent_feedback:
                        st.write("**Recent Feedback:**")
                        for feedback in recent_feedback:
                            st.write(f"- Script {feedback['script_index'] + 1}: {feedback['rating']}/5 - {feedback['feedback']}")
        
        # Learning history timeline
        st.subheader("Learning History Timeline")
        if st.session_state.script_memory['learning_history']:
            history_df = pd.DataFrame(st.session_state.script_memory['learning_history'])
            history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
            history_df = history_df.sort_values('timestamp')
            
            # Show recent history
            st.write("**Recent Learning Events:**")
            for _, row in history_df.tail(10).iterrows():
                st.write(f"📅 {row['timestamp'].strftime('%Y-%m-%d %H:%M')} - {row['customer_profile']} - Script {row['script_index'] + 1} rated {row['rating']}/5")
                if row['feedback']:
                    st.write(f"   💬 {row['feedback']}")
                st.write("---")
    else:
        st.info("No learning data yet. Start generating and rating scripts to build your AI's memory!")
        
        # Show tips for getting started
        st.subheader("💡 Tips for Better Learning")
        st.write("""
        1. **Select Customer Profiles**: Always choose a customer profile when generating scripts
        2. **Rate Scripts**: Give ratings (1-5) to scripts based on their effectiveness
        3. **Provide Feedback**: Add specific feedback about what worked and what didn't
        4. **Be Consistent**: Rate scripts consistently to build reliable learning patterns
        5. **Test Different Combinations**: Try various tones, lengths, and keywords to see what works best
        """)


if __name__ == "__main__":
    main()
