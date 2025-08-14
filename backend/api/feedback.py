import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from models.schemas import (
    CustomerSegment,
    FeedbackResponse,
    MemoryUpdateRequest,
    ProductCategory,
    ScriptFeedback,
)
from services.compliance_service import ComplianceService
from services.qdrant_service import QdrantService

logger = logging.getLogger(__name__)

router = APIRouter()


# Dependency injection
async def get_qdrant_service() -> QdrantService:
    return QdrantService()


async def get_compliance_service() -> ComplianceService:
    return ComplianceService()


@router.post("/submit", response_model=FeedbackResponse)
async def submit_feedback(
    feedback: ScriptFeedback,
    background_tasks: BackgroundTasks,
    qdrant_service: QdrantService = Depends(get_qdrant_service),
):
    """Submit feedback for a generated script"""

    try:
        feedback_id = str(uuid.uuid4())

        logger.info(f"Received feedback {feedback_id} for script {feedback.script_id}")

        # Store feedback in vector database (background task)
        background_tasks.add_task(
            store_feedback_in_background, qdrant_service, feedback, feedback_id
        )

        # Update learning memory (background task)
        background_tasks.add_task(update_learning_memory, qdrant_service, feedback)

        return FeedbackResponse(
            success=True,
            message="Feedback submitted successfully",
            feedback_id=feedback_id,
            script_id=feedback.script_id,
            ca_id=feedback.ca_id,
        )

    except Exception as e:
        logger.error(f"Failed to submit feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to submit feedback: {str(e)}")


@router.get("/script/{script_id}", response_model=List[ScriptFeedback])
async def get_script_feedback(
    script_id: str, qdrant_service: QdrantService = Depends(get_qdrant_service)
):
    """Get all feedback for a specific script"""

    try:
        # This would typically query a database, but for now we'll return empty
        # In a real implementation, you'd store feedback in a relational database
        # and use Qdrant for similarity search and learning

        logger.info(f"Retrieved feedback for script {script_id}")
        return []

    except Exception as e:
        logger.error(f"Failed to get script feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get script feedback: {str(e)}")


@router.get("/ca/{ca_id}", response_model=List[ScriptFeedback])
async def get_ca_feedback(
    ca_id: str, limit: int = 50, qdrant_service: QdrantService = Depends(get_qdrant_service)
):
    """Get feedback submitted by a specific Client Advisor"""

    try:
        # This would typically query a database
        logger.info(f"Retrieved feedback for CA {ca_id}")
        return []

    except Exception as e:
        logger.error(f"Failed to get CA feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get CA feedback: {str(e)}")


@router.get("/insights", response_model=Dict[str, Any])
async def get_learning_insights(
    customer_segment: CustomerSegment = None,
    product_category: ProductCategory = None,
    days_back: int = 30,
    qdrant_service: QdrantService = Depends(get_qdrant_service),
):
    """Get learning insights from feedback data"""

    try:
        insights = await qdrant_service.get_learning_insights(
            customer_segment=customer_segment.value if customer_segment else None,
            product_category=product_category.value if product_category else None,
            days_back=days_back,
        )

        logger.info(f"Generated learning insights for {days_back} days")
        return insights

    except Exception as e:
        logger.error(f"Failed to get learning insights: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get learning insights: {str(e)}")


@router.post("/memory/update")
async def update_learning_memory(
    request: MemoryUpdateRequest, qdrant_service: QdrantService = Depends(get_qdrant_service)
):
    """Update learning memory with new feedback"""

    try:
        # Store feedback for learning
        await qdrant_service.store_feedback(
            script_id=request.script_id,
            feedback=request.feedback.dict(),
            customer_segment=request.customer_segment.value,
            product_category=request.product_category.value,
        )

        logger.info(f"Updated learning memory for script {request.script_id}")

        return {"success": True, "message": "Learning memory updated successfully"}

    except Exception as e:
        logger.error(f"Failed to update learning memory: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update learning memory: {str(e)}")


@router.get("/analytics", response_model=Dict[str, Any])
async def get_feedback_analytics(
    days_back: int = 30, qdrant_service: QdrantService = Depends(get_qdrant_service)
):
    """Get comprehensive feedback analytics"""

    try:
        # Get overall insights
        overall_insights = await qdrant_service.get_learning_insights(days_back=days_back)

        # Get insights by customer segment
        segment_insights = {}
        for segment in CustomerSegment:
            segment_insights[segment.value] = await qdrant_service.get_learning_insights(
                customer_segment=segment.value, days_back=days_back
            )

        # Get insights by product category
        category_insights = {}
        for category in ProductCategory:
            category_insights[category.value] = await qdrant_service.get_learning_insights(
                product_category=category.value, days_back=days_back
            )

        analytics = {
            "overall": overall_insights,
            "by_segment": segment_insights,
            "by_category": category_insights,
            "period": f"Last {days_back} days",
            "generated_at": datetime.utcnow().isoformat(),
        }

        logger.info(f"Generated feedback analytics for {days_back} days")
        return analytics

    except Exception as e:
        logger.error(f"Failed to get feedback analytics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get feedback analytics: {str(e)}")


@router.get("/health")
async def feedback_service_health():
    """Health check for feedback service"""

    return {"service": "feedback", "status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# Background task functions
async def store_feedback_in_background(
    qdrant_service: QdrantService, feedback: ScriptFeedback, feedback_id: str
):
    """Store feedback in the vector database"""

    try:
        # Store feedback for learning purposes
        await qdrant_service.store_feedback(
            script_id=feedback.script_id,
            feedback={
                "feedback_id": feedback_id,
                "ca_id": feedback.ca_id,
                "feedback_type": feedback.feedback_type.value,
                "rating": feedback.rating,
                "comments": feedback.comments,
                "selected": feedback.selected,
                "customer_response": feedback.customer_response,
            },
            customer_segment="luxury_enthusiast",  # Default, would come from actual data
            product_category="handbags",  # Default, would come from actual data
        )

        logger.info(f"Stored feedback {feedback_id} in background")

    except Exception as e:
        logger.error(f"Background feedback storage failed: {e}")


async def update_learning_memory(qdrant_service: QdrantService, feedback: ScriptFeedback):
    """Update learning memory with new feedback data"""

    try:
        # This would typically involve more sophisticated learning algorithms
        # For now, we're just storing the feedback

        logger.info(f"Updated learning memory for feedback on script {feedback.script_id}")

    except Exception as e:
        logger.error(f"Learning memory update failed: {e}")
