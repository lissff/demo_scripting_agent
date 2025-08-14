import logging
import time
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.security import HTTPBearer
from models.schemas import (
    ScriptGenerationRequest,
    ScriptGenerationResponse,
    ScriptOption,
)
from services.compliance_service import ComplianceService
from services.ollama_service import OllamaService
from services.qdrant_service import QdrantService
from services.segmentation_service import SegmentationService
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
security = HTTPBearer()

router = APIRouter()


# Dependency injection
async def get_ollama_service() -> OllamaService:
    return OllamaService()


async def get_qdrant_service() -> QdrantService:
    return QdrantService()


async def get_compliance_service() -> ComplianceService:
    return ComplianceService()


async def get_segmentation_service() -> SegmentationService:
    return SegmentationService()


@router.post("/generate", response_model=ScriptGenerationResponse)
async def generate_scripts(
    request: ScriptGenerationRequest,
    background_tasks: BackgroundTasks,
    ollama_service: OllamaService = Depends(get_ollama_service),
    qdrant_service: QdrantService = Depends(get_qdrant_service),
    compliance_service: ComplianceService = Depends(get_compliance_service),
    segmentation_service: SegmentationService = Depends(get_segmentation_service),
):
    """Generate personalized sales scripts based on input parameters with segmentation"""

    start_time = time.time()
    generation_id = str(uuid.uuid4())

    try:
        logger.info(f"Starting script generation {generation_id} for keywords: {request.keywords}")

        # Analyze customer behavior for segmentation if customer data is provided
        customer_profile = None
        segmentation_insights = None

        if request.customer_data:
            try:
                # Analyze customer behavior
                purchase_history = request.customer_data.get("purchase_history", [])
                customer_profile = segmentation_service.analyze_customer_behavior(
                    request.customer_data, purchase_history
                )

                # Get segmentation strategy insights
                strategy_config = segmentation_service.get_segmentation_strategy(
                    customer_profile.segment, customer_profile.tier
                )

                segmentation_insights = {
                    "segment": customer_profile.segment.value,
                    "tier": customer_profile.tier.value,
                    "primary_strategies": [s.value for s in strategy_config.primary_strategies],
                    "secondary_strategies": [s.value for s in strategy_config.secondary_strategies],
                    "tone_emphasis": [t.value for t in strategy_config.tone_emphasis],
                    "product_focus": [p.value for p in strategy_config.product_focus],
                    "price_sensitivity": strategy_config.price_sensitivity,
                    "exclusivity_level": strategy_config.exclusivity_level,
                    "personalization_depth": strategy_config.personalization_depth,
                }

                logger.info(
                    f"Customer segmented as {customer_profile.segment.value} at {customer_profile.tier.value} tier"
                )

            except Exception as e:
                logger.warning(f"Segmentation analysis failed: {e}, using basic generation")
                customer_profile = None
                segmentation_insights = None

        # Generate scripts using Ollama with segmentation
        scripts = await ollama_service.generate_multiple_scripts(
            keywords=request.keywords,
            trends=request.trends,
            product_info=request.product_info,
            customer_data=request.customer_data,
            tone=request.tone,
            length=request.length,
            variations=request.variations,
            use_segmentation=customer_profile is not None,
        )

        if not scripts:
            raise HTTPException(status_code=500, detail="Failed to generate any scripts")

        # Check compliance for each script
        compliance_checks = []
        for script in scripts:
            compliance = await compliance_service.check_script_compliance(script.content)
            script.compliance_score = compliance.overall_compliance
            compliance_checks.append(compliance)

        # Calculate relevance scores using vector similarity
        for script in scripts:
            # Search for similar scripts to calculate relevance
            similar_scripts, _ = await qdrant_service.search_similar_scripts(
                query=script.content, limit=5, score_threshold=0.5
            )

            if similar_scripts:
                # Calculate average similarity score
                avg_score = sum(score for _, score in similar_scripts) / len(similar_scripts)
                script.relevance_score = min(avg_score, 1.0)
            else:
                script.relevance_score = 0.8  # Default score for new scripts

        # Store scripts in vector database (background task)
        background_tasks.add_task(
            store_scripts_in_background, qdrant_service, scripts, request, segmentation_insights
        )

        processing_time = time.time() - start_time

        logger.info(f"Generated {len(scripts)} scripts in {processing_time:.2f}s")

        # Add segmentation insights to response metadata
        response_metadata = {
            "generation_id": generation_id,
            "segmentation_insights": segmentation_insights,
            "customer_profile": customer_profile.dict() if customer_profile else None,
        }

        return ScriptGenerationResponse(
            success=True,
            message=f"Successfully generated {len(scripts)} scripts",
            scripts=scripts,
            generation_id=generation_id,
            total_variations=len(scripts),
            processing_time=processing_time,
        )

    except Exception as e:
        logger.error(f"Script generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Script generation failed: {str(e)}")


@router.post("/generate/segmented", response_model=ScriptGenerationResponse)
async def generate_segmented_scripts(
    request: ScriptGenerationRequest,
    background_tasks: BackgroundTasks,
    segmentation_service: SegmentationService = Depends(get_segmentation_service),
    ollama_service: OllamaService = Depends(get_ollama_service),
    qdrant_service: QdrantService = Depends(get_qdrant_service),
    compliance_service: ComplianceService = Depends(get_compliance_service),
):
    """Generate scripts specifically using segmentation strategies"""

    if not request.customer_data:
        raise HTTPException(
            status_code=400, detail="Customer data is required for segmented script generation"
        )

    start_time = time.time()
    generation_id = str(uuid.uuid4())

    try:
        logger.info(f"Starting segmented script generation {generation_id}")

        # Analyze customer behavior
        purchase_history = request.customer_data.get("purchase_history", [])
        customer_profile = segmentation_service.analyze_customer_behavior(
            request.customer_data, purchase_history
        )

        # Get segmentation strategy
        strategy_config = segmentation_service.get_segmentation_strategy(
            customer_profile.segment, customer_profile.tier
        )

        # Generate scripts for each primary strategy
        all_scripts = []

        for strategy in strategy_config.primary_strategies:
            try:
                # Create strategy-specific request
                strategy_request = request.copy()
                strategy_request.keywords = request.keywords + [strategy.value.replace("_", " ")]

                # Generate script for this strategy
                scripts = await ollama_service.generate_multiple_scripts(
                    keywords=strategy_request.keywords,
                    trends=request.trends,
                    product_info=request.product_info,
                    customer_data=request.customer_data,
                    tone=request.tone,
                    length=request.length,
                    variations=1,  # One script per strategy
                    use_segmentation=True,
                )

                if scripts:
                    # Add strategy metadata
                    for script in scripts:
                        script.metadata["segmentation_strategy"] = strategy.value
                        script.metadata["customer_segment"] = customer_profile.segment.value
                        script.metadata["customer_tier"] = customer_profile.tier.value

                    all_scripts.extend(scripts)

            except Exception as e:
                logger.error(f"Failed to generate script for strategy {strategy.value}: {e}")
                continue

        if not all_scripts:
            raise HTTPException(status_code=500, detail="Failed to generate any segmented scripts")

        # Check compliance and calculate scores
        for script in all_scripts:
            compliance = await compliance_service.check_script_compliance(script.content)
            script.compliance_score = compliance.overall_compliance

            # Calculate relevance score
            similar_scripts, _ = await qdrant_service.search_similar_scripts(
                query=script.content, limit=5, score_threshold=0.5
            )

            if similar_scripts:
                avg_score = sum(score for _, score in similar_scripts) / len(similar_scripts)
                script.relevance_score = min(avg_score, 1.0)
            else:
                script.relevance_score = 0.8

        # Store scripts
        background_tasks.add_task(
            store_scripts_in_background,
            qdrant_service,
            all_scripts,
            request,
            {
                "segment": customer_profile.segment.value,
                "tier": customer_profile.tier.value,
                "strategies_used": [s.value for s in strategy_config.primary_strategies],
            },
        )

        processing_time = time.time() - start_time

        logger.info(f"Generated {len(all_scripts)} segmented scripts in {processing_time:.2f}s")

        return ScriptGenerationResponse(
            success=True,
            message=f"Successfully generated {len(all_scripts)} segmented scripts",
            scripts=all_scripts,
            generation_id=generation_id,
            total_variations=len(all_scripts),
            processing_time=processing_time,
        )

    except Exception as e:
        logger.error(f"Segmented script generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Segmented script generation failed: {str(e)}")


@router.get("/segmentation/insights/{customer_id}")
async def get_customer_segmentation_insights(
    customer_id: str, segmentation_service: SegmentationService = Depends(get_segmentation_service)
):
    """Get customer segmentation insights and strategy recommendations"""

    try:
        # This would typically fetch customer data from CRM
        # For now, return mock data
        mock_customer_data = {
            "customer_id": customer_id,
            "purchase_history": [
                {"amount": 15000, "category": "handbags", "purchase_date": "2024-12-15"},
                {"amount": 8000, "category": "jewelry", "purchase_date": "2024-10-22"},
                {"amount": 12000, "category": "watches", "purchase_date": "2024-08-30"},
            ],
            "visit_dates": ["2024-12-15", "2024-10-22", "2024-08-30", "2024-06-15"],
            "social_media_following": True,
            "event_attendance": ["Spring Collection Preview", "VIP Shopping Event"],
            "events_invited": 3,
        }

        # Analyze customer behavior
        customer_profile = segmentation_service.analyze_customer_behavior(
            mock_customer_data, mock_customer_data["purchase_history"]
        )

        # Get strategy configuration
        strategy_config = segmentation_service.get_segmentation_strategy(
            customer_profile.segment, customer_profile.tier
        )

        insights = {
            "customer_id": customer_id,
            "behavior_profile": customer_profile.dict(),
            "segmentation_strategy": {
                "segment": strategy_config.segment.value,
                "tier": strategy_config.tier.value,
                "primary_strategies": [s.value for s in strategy_config.primary_strategies],
                "secondary_strategies": [s.value for s in strategy_config.secondary_strategies],
                "tone_emphasis": [t.value for t in strategy_config.tone_emphasis],
                "product_focus": [p.value for p in strategy_config.product_focus],
                "price_sensitivity": strategy_config.price_sensitivity,
                "exclusivity_level": strategy_config.exclusivity_level,
                "personalization_depth": strategy_config.personalization_depth,
                "urgency_level": strategy_config.urgency_level,
            },
            "recommendations": {
                "scripting_approach": f"Focus on {strategy_config.primary_strategies[0].value.replace('_', ' ')} strategy",
                "tone_recommendation": f"Emphasize {strategy_config.tone_emphasis[0].value} tone",
                "product_recommendation": f"Highlight {strategy_config.product_focus[0].value} category",
                "personalization_level": strategy_config.personalization_depth,
            },
        }

        return {"success": True, "insights": insights}

    except Exception as e:
        logger.error(f"Failed to get segmentation insights: {e}")
        raise HTTPException(
            status_code=500, detail=f"Failed to get segmentation insights: {str(e)}"
        )


@router.get("/similar/{script_id}", response_model=List[ScriptOption])
async def find_similar_scripts(
    script_id: str,
    limit: int = 5,
    score_threshold: float = 0.7,
    qdrant_service: QdrantService = Depends(get_qdrant_service),
):
    """Find similar scripts based on a given script ID"""

    try:
        # First, get the original script
        # This would typically come from a database, but for now we'll search
        similar_scripts, scores = await qdrant_service.search_similar_scripts(
            query=script_id,  # Using script_id as query for now
            limit=limit,
            score_threshold=score_threshold,
        )

        return [script for script, _ in similar_scripts]

    except Exception as e:
        logger.error(f"Failed to find similar scripts: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to find similar scripts: {str(e)}")


@router.get("/trending", response_model=List[ScriptOption])
async def get_trending_scripts(
    days: int = 7, limit: int = 10, qdrant_service: QdrantService = Depends(get_qdrant_service)
):
    """Get trending scripts based on recent feedback and usage"""

    try:
        # Get learning insights for trending analysis
        insights = await qdrant_service.get_learning_insights(days_back=days)

        # For now, return empty list - this would be implemented with actual trending logic
        # In a real implementation, you'd analyze feedback patterns and script performance

        return []

    except Exception as e:
        logger.error(f"Failed to get trending scripts: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get trending scripts: {str(e)}")


@router.post("/analyze-tone")
async def analyze_script_tone(
    text: str, ollama_service: OllamaService = Depends(get_ollama_service)
):
    """Analyze the tone of a given text"""

    try:
        tone_scores = await ollama_service.analyze_tone(text)

        return {"success": True, "tone_analysis": tone_scores, "text_length": len(text)}

    except Exception as e:
        logger.error(f"Tone analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Tone analysis failed: {str(e)}")


@router.get("/health")
async def script_generation_health():
    """Health check for script generation service"""

    return {"service": "script_generation", "status": "healthy", "timestamp": time.time()}


# Background task functions
async def store_scripts_in_background(
    qdrant_service: QdrantService,
    scripts: List[ScriptOption],
    request: ScriptGenerationRequest,
    segmentation_insights: Optional[Dict[str, Any]] = None,
):
    """Store generated scripts in the vector database with segmentation metadata"""

    try:
        for script in scripts:
            metadata = {
                "generation_request": request.dict(),
                "compliance_score": script.compliance_score,
                "relevance_score": script.relevance_score,
                "segmentation_insights": segmentation_insights,
            }

            await qdrant_service.store_script(script, metadata)

        logger.info(f"Stored {len(scripts)} scripts in background")

    except Exception as e:
        logger.error(f"Background script storage failed: {e}")
