import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from models.schemas import ScriptGenerationRequest
from services.ai_orchestration_service import AIOrchestrationService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/generate-advanced")
async def generate_advanced_scripts(request: ScriptGenerationRequest) -> Dict[str, Any]:
    """
    Generate advanced AI-powered sales scripts using orchestration service.
    
    This endpoint provides:
    - Multi-stage script generation with validation
    - AI-powered enhancement and optimization
    - Performance prediction and recommendations
    - Adaptive learning and quality assurance
    """
    try:
        logger.info(f"Advanced script generation requested for {len(request.keywords)} keywords")
        
        # Determine use case based on customer data and request
        use_case = _determine_use_case(request.customer_data, request.product_info)
        
        async with AIOrchestrationService() as orchestration_service:
            # Generate scripts using intelligent orchestration
            result = await orchestration_service.intelligent_script_generation(
                keywords=request.keywords,
                trends=request.trends or [],
                product_info=request.product_info or {},
                customer_data=request.customer_data or {},
                tone=request.tone.value,
                length=request.length or 500,
                variations=request.variations or 3,
                use_case=use_case
            )
            
            if "error" in result:
                raise HTTPException(status_code=500, detail=result["error"])
            
            # Format response for API
            response = {
                "success": True,
                "message": "Advanced scripts generated successfully",
                "orchestration_id": result["orchestration_id"],
                "scripts": _format_scripts_for_response(result["scripts"]),
                "performance_insights": result["performance_insights"],
                "success_metrics": result["success_metrics"],
                "recommendations": result["recommendations"],
                "generation_time": result["generation_time"],
                "use_case": use_case,
                "strategy_used": result["strategy_used"]
            }
            
            logger.info(f"Advanced script generation completed: {result['success_metrics']['success_rate']:.2f} success rate")
            return response
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Advanced script generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Script generation failed: {str(e)}")


@router.post("/generate-with-strategy")
async def generate_scripts_with_strategy(
    request: ScriptGenerationRequest,
    strategy: str = "standard_customer"
) -> Dict[str, Any]:
    """
    Generate scripts using a specific orchestration strategy.
    
    Available strategies:
    - high_value_customer: Maximum quality and validation
    - standard_customer: Balanced quality and efficiency
    - new_customer: Enhanced analysis for new customers
    - seasonal_campaign: Comprehensive validation for campaigns
    """
    try:
        logger.info(f"Strategy-based script generation requested: {strategy}")
        
        # Validate strategy
        valid_strategies = ["high_value_customer", "standard_customer", "new_customer", "seasonal_campaign"]
        if strategy not in valid_strategies:
            raise HTTPException(status_code=400, detail=f"Invalid strategy. Must be one of: {valid_strategies}")
        
        async with AIOrchestrationService() as orchestration_service:
            # Generate scripts with specific strategy
            result = await orchestration_service.intelligent_script_generation(
                keywords=request.keywords,
                trends=request.trends or [],
                product_info=request.product_info or {},
                customer_data=request.customer_data or {},
                tone=request.tone.value,
                length=request.length or 500,
                variations=request.variations or 3,
                use_case=strategy
            )
            
            if "error" in result:
                raise HTTPException(status_code=500, detail=result["error"])
            
            response = {
                "success": True,
                "message": f"Scripts generated using {strategy} strategy",
                "orchestration_id": result["orchestration_id"],
                "scripts": _format_scripts_for_response(result["scripts"]),
                "performance_insights": result["performance_insights"],
                "success_metrics": result["success_metrics"],
                "recommendations": result["recommendations"],
                "generation_time": result["generation_time"],
                "strategy_used": strategy
            }
            
            return response
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Strategy-based script generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Script generation failed: {str(e)}")


@router.get("/orchestration-insights")
async def get_orchestration_insights() -> Dict[str, Any]:
    """
    Get insights about orchestration performance and learning.
    
    Returns:
    - Performance metrics
    - Orchestration strategies
    - Learning insights
    - Optimization recommendations
    """
    try:
        async with AIOrchestrationService() as orchestration_service:
            insights = await orchestration_service.get_orchestration_insights()
            
            if "error" in insights:
                raise HTTPException(status_code=500, detail=insights["error"])
            
            return {
                "success": True,
                "message": "Orchestration insights retrieved successfully",
                "insights": insights
            }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get orchestration insights: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights: {str(e)}")


@router.post("/enhance-existing")
async def enhance_existing_script(
    script_content: str,
    customer_data: Optional[Dict[str, Any]] = None,
    product_info: Optional[Dict[str, Any]] = None,
    enhancement_focus: Optional[str] = None
) -> Dict[str, Any]:
    """
    Enhance an existing script using AI capabilities.
    
    Enhancement focus options:
    - emotional_resonance: Improve emotional connection
    - conversion_optimization: Strengthen call-to-action
    - brand_alignment: Better luxury positioning
    - readability: Improve clarity and flow
    """
    try:
        logger.info("Script enhancement requested")
        
        async with AIOrchestrationService() as orchestration_service:
            # Use AI capabilities service for enhancement
            ai_analysis = await orchestration_service.ai_capabilities.comprehensive_ai_analysis(
                script_content,
                {
                    "customer_profile": customer_data or {},
                    "product_context": product_info or {},
                    "enhancement_focus": enhancement_focus
                }
            )
            
            if "error" in ai_analysis:
                raise HTTPException(status_code=500, detail=ai_analysis["error"])
            
            # Apply enhancements based on AI analysis
            enhanced_script = await orchestration_service._apply_ai_enhancements(
                script_content, ai_analysis, {"enhancement_focus": enhancement_focus}
            )
            
            # Validate enhanced script
            validation_report = await orchestration_service.guardrail_agent.comprehensive_validation(
                enhanced_script,
                customer_data or {},
                product_info or {},
                [],
                None
            )
            
            response = {
                "success": True,
                "message": "Script enhanced successfully",
                "original_script": script_content,
                "enhanced_script": enhanced_script,
                "ai_analysis": ai_analysis,
                "validation_report": validation_report,
                "enhancement_focus": enhancement_focus
            }
            
            return response
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Script enhancement failed: {e}")
        raise HTTPException(status_code=500, detail=f"Script enhancement failed: {str(e)}")


@router.post("/ab-testing")
async def generate_ab_testing_variations(
    base_script: str,
    test_parameters: Dict[str, Any],
    target_metrics: List[str]
) -> Dict[str, Any]:
    """
    Generate A/B testing variations for script optimization.
    
    Test parameters can include:
    - tone_variations: Different emotional approaches
    - structure_variations: Different narrative flows
    - cta_variations: Different call-to-action approaches
    - length_variations: Different detail levels
    """
    try:
        logger.info("A/B testing variations generation requested")
        
        async with AIOrchestrationService() as orchestration_service:
            # Generate A/B testing variations
            variations = await orchestration_service.ai_capabilities.ab_testing_generation(
                base_script,
                test_parameters,
                target_metrics
            )
            
            if "error" in variations:
                raise HTTPException(status_code=500, detail=variations["error"])
            
            response = {
                "success": True,
                "message": "A/B testing variations generated successfully",
                "base_script": base_script,
                "variations": variations.get("data", {}).get("variations", []),
                "test_strategy": variations.get("data", {}).get("test_strategy", ""),
                "success_metrics": variations.get("data", {}).get("success_metrics", []),
                "analysis_recommendations": variations.get("data", {}).get("analysis_recommendations", [])
            }
            
            return response
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"A/B testing generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"A/B testing generation failed: {str(e)}")


@router.post("/real-time-adaptation")
async def adapt_script_real_time(
    current_script: str,
    live_feedback: Dict[str, Any],
    market_updates: Dict[str, Any],
    performance_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Adapt script in real-time based on live data and feedback.
    
    This endpoint enables:
    - Immediate response to customer feedback
    - Adaptation to market changes
    - Performance-based optimization
    - Real-time learning and improvement
    """
    try:
        logger.info("Real-time script adaptation requested")
        
        async with AIOrchestrationService() as orchestration_service:
            # Perform real-time adaptation
            adaptation = await orchestration_service.ai_capabilities.real_time_adaptation(
                current_script,
                live_feedback,
                market_updates,
                performance_data
            )
            
            if "error" in adaptation:
                raise HTTPException(status_code=500, detail=adaptation["error"])
            
            response = {
                "success": True,
                "message": "Script adapted in real-time",
                "original_script": current_script,
                "adapted_script": adaptation.get("data", {}).get("adapted_script", current_script),
                "adaptation_needed": adaptation.get("data", {}).get("adaptation_needed", False),
                "adaptation_type": adaptation.get("data", {}).get("adaptation_type", "none"),
                "adaptation_reasons": adaptation.get("data", {}).get("adaptation_reasons", []),
                "expected_improvements": adaptation.get("data", {}).get("expected_improvements", []),
                "monitoring_recommendations": adaptation.get("data", {}).get("monitoring_recommendations", [])
            }
            
            return response
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Real-time adaptation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Real-time adaptation failed: {str(e)}")


def _determine_use_case(customer_data: Optional[Dict[str, Any]], product_info: Optional[Dict[str, Any]]) -> str:
    """Determine the appropriate orchestration use case based on input data"""
    try:
        if not customer_data:
            return "standard_customer"
        
        # Check for high-value customer indicators
        customer_tier = customer_data.get("tier", "standard")
        customer_segment = customer_data.get("segment", "standard")
        purchase_history = customer_data.get("purchase_history", [])
        
        if customer_tier in ["vvip", "vip"] or customer_segment in ["vvip", "multi_timer"]:
            return "high_value_customer"
        
        # Check for new customer indicators
        if len(purchase_history) <= 1 or customer_data.get("customer_since_days", 365) <= 30:
            return "new_customer"
        
        # Check for seasonal campaign indicators
        if product_info and product_info.get("category") in ["seasonal", "limited_edition"]:
            return "seasonal_campaign"
        
        return "standard_customer"
        
    except Exception as e:
        logger.warning(f"Error determining use case: {e}")
        return "standard_customer"


def _format_scripts_for_response(scripts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Format scripts for API response"""
    try:
        formatted_scripts = []
        
        for script in scripts:
            formatted_script = {
                "id": script.get("id", ""),
                "content": script.get("content", ""),
                "generation_stage": script.get("generation_stage", "unknown"),
                "quality_score": script.get("final_quality_score", script.get("quality_score", 0.0)),
                "compliance_status": script.get("compliance_status", "unknown"),
                "enhancement_potential": script.get("enhancement_potential", 0.0)
            }
            
            # Add validation report if available
            if "validation_report" in script:
                formatted_script["validation"] = {
                    "overall_score": script["validation_report"].get("overall_score", 0.0),
                    "risk_level": script["validation_report"].get("risk_level", "unknown"),
                    "recommendations": script["validation_report"].get("recommendations", [])
                }
            
            # Add AI analysis if available
            if "ai_analysis" in script:
                formatted_script["ai_analysis"] = {
                    "overall_score": script["ai_analysis"].get("overall_ai_score", 0.0),
                    "insights": script["ai_analysis"].get("ai_insights", []),
                    "recommendations": script["ai_analysis"].get("ai_recommendations", [])
                }
            
            # Add rejection reason if applicable
            if script.get("compliance_status") == "rejected":
                formatted_script["rejection_reason"] = script.get("rejection_reason", "Unknown")
            
            formatted_scripts.append(formatted_script)
        
        return formatted_scripts
        
    except Exception as e:
        logger.error(f"Error formatting scripts for response: {e}")
        return []
