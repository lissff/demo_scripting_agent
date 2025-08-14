import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from services.ai_capabilities_service import AICapabilitiesService
from services.guardrail_agent import GuardrailAgent
from services.ollama_service import OllamaService
from services.segmentation_service import SegmentationService
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AIOrchestrationService:
    """
    AI Orchestration Service that coordinates all AI capabilities for optimal results.
    
    This service provides:
    1. Intelligent Script Generation: Multi-stage generation with validation
    2. Adaptive Learning: Continuous improvement based on feedback
    3. Quality Assurance: Multi-layer validation and enhancement
    4. Performance Optimization: A/B testing and real-time adaptation
    5. Strategic Insights: Business intelligence and market analysis
    """

    def __init__(self):
        self.ollama_service = OllamaService()
        self.guardrail_agent = GuardrailAgent()
        self.ai_capabilities = AICapabilitiesService()
        self.segmentation_service = SegmentationService()
        
        # Get available Ollama models for intelligent orchestration
        self.available_models = self._get_available_models()
        
        # Initialize orchestration strategies
        self.orchestration_strategies = self._initialize_orchestration_strategies()
        self.performance_tracking = self._initialize_performance_tracking()

    def _get_available_models(self) -> List[str]:
        """Get available Ollama models for intelligent orchestration"""
        try:
            # Use the ollama service to get available models
            return self.ollama_service.get_available_models()
        except Exception as e:
            logger.warning(f"Failed to get Ollama models: {e}")
            return ["llama3:latest"]  # Fallback to default model

    def _initialize_orchestration_strategies(self) -> Dict[str, Dict[str, Any]]:
        """Initialize orchestration strategies for different use cases"""
        return {
            "high_value_customer": {
                "validation_strictness": "high",
                "ai_analysis_depth": "comprehensive",
                "quality_threshold": 0.9,
                "adaptation_frequency": "real_time",
                "learning_priority": "high"
            },
            "standard_customer": {
                "validation_strictness": "medium",
                "ai_analysis_depth": "standard",
                "quality_threshold": 0.8,
                "adaptation_frequency": "batch",
                "learning_priority": "medium"
            },
            "new_customer": {
                "validation_strictness": "medium",
                "ai_analysis_depth": "enhanced",
                "quality_threshold": 0.85,
                "adaptation_frequency": "real_time",
                "learning_priority": "high"
            },
            "seasonal_campaign": {
                "validation_strictness": "high",
                "ai_analysis_depth": "comprehensive",
                "quality_threshold": 0.9,
                "adaptation_frequency": "continuous",
                "learning_priority": "critical"
            }
        }

    def _initialize_performance_tracking(self) -> Dict[str, Any]:
        """Initialize performance tracking for orchestration"""
        return {
            "orchestration_sessions": 0,
            "successful_generations": 0,
            "quality_improvements": 0,
            "adaptation_success_rate": 0.0,
            "learning_effectiveness": 0.0,
            "average_generation_time": 0.0,
            "customer_satisfaction": 0.0,
            "last_updated": datetime.utcnow()
        }

    async def intelligent_script_generation(
        self,
        keywords: List[str],
        trends: List[str],
        product_info: Dict[str, Any],
        customer_data: Dict[str, Any],
        tone: str,
        length: int,
        variations: int,
        use_case: str = "standard_customer"
    ) -> Dict[str, Any]:
        """
        Intelligent script generation with multi-stage validation and enhancement
        """
        try:
            start_time = datetime.utcnow()
            logger.info(f"Starting intelligent script generation for use case: {use_case}")
            
            # Get orchestration strategy
            strategy = self.orchestration_strategies.get(use_case, self.orchestration_strategies["standard_customer"])
            
            # Stage 1: Initial script generation
            initial_scripts = await self._generate_initial_scripts(
                keywords, trends, product_info, customer_data, tone, length, variations
            )
            
            # Stage 2: Multi-layer validation and enhancement
            enhanced_scripts = await self._enhance_scripts_with_ai(
                initial_scripts, customer_data, product_info, strategy
            )
            
            # Stage 3: Quality assurance and optimization
            final_scripts = await self._optimize_scripts(
                enhanced_scripts, strategy, customer_data
            )
            
            # Stage 4: Performance prediction and recommendations
            performance_insights = await self._predict_performance(
                final_scripts, customer_data, product_info, strategy
            )
            
            # Compile comprehensive results
            orchestration_result = self._compile_orchestration_result(
                final_scripts, performance_insights, strategy, start_time
            )
            
            # Update performance tracking
            self._update_performance_tracking(orchestration_result, start_time)
            
            logger.info(f"Intelligent script generation completed in {orchestration_result['generation_time']:.2f}s")
            return orchestration_result
            
        except Exception as e:
            logger.error(f"Intelligent script generation failed: {e}")
            return self._generate_fallback_result(keywords, customer_data, str(e))

    async def _generate_initial_scripts(
        self,
        keywords: List[str],
        trends: List[str],
        product_info: Dict[str, Any],
        customer_data: Dict[str, Any],
        tone: str,
        length: int,
        variations: int
    ) -> List[Dict[str, Any]]:
        """Generate initial scripts using Ollama service"""
        try:
            scripts = []
            
            for i in range(variations):
                script_content = await self.ollama_service.generate_script(
                    keywords=keywords,
                    trends=trends,
                    product_info=product_info,
                    customer_data=customer_data,
                    tone=tone,
                    length=length,
                    use_segmentation=True
                )
                
                scripts.append({
                    "id": f"initial_{i+1}",
                    "content": script_content,
                    "generation_stage": "initial",
                    "quality_score": 0.0,
                    "enhancement_potential": 0.0
                })
            
            return scripts
            
        except Exception as e:
            logger.error(f"Initial script generation failed: {e}")
            return []

    async def _enhance_scripts_with_ai(
        self,
        scripts: List[Dict[str, Any]],
        customer_data: Dict[str, Any],
        product_info: Dict[str, Any],
        strategy: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Enhance scripts using AI capabilities service"""
        try:
            enhanced_scripts = []
            
            for script in scripts:
                # Comprehensive AI analysis
                ai_analysis = await self.ai_capabilities.comprehensive_ai_analysis(
                    script["content"],
                    {
                        "customer_profile": customer_data,
                        "product_context": product_info,
                        "market_context": {},
                        "historical_performance": {},
                        "customer_segment": customer_data.get("segment", "standard")
                    }
                )
                
                # Apply AI insights to enhance script
                enhanced_content = await self._apply_ai_enhancements(
                    script["content"], ai_analysis, strategy
                )
                
                enhanced_scripts.append({
                    **script,
                    "content": enhanced_content,
                    "generation_stage": "enhanced",
                    "ai_analysis": ai_analysis,
                    "quality_score": ai_analysis.get("overall_ai_score", 0.0),
                    "enhancement_potential": self._calculate_enhancement_potential(ai_analysis)
                })
            
            return enhanced_scripts
            
        except Exception as e:
            logger.error(f"Script enhancement failed: {e}")
            return scripts

    async def _apply_ai_enhancements(
        self,
        script_content: str,
        ai_analysis: Dict[str, Any],
        strategy: Dict[str, Any]
    ) -> str:
        """Apply AI insights to enhance script content"""
        try:
            # Get AI recommendations
            recommendations = ai_analysis.get("ai_recommendations", [])
            
            if not recommendations:
                return script_content
            
            # Create enhancement prompt
            enhancement_prompt = f"""
            Enhance this luxury sales script based on the following AI insights:
            
            Original Script:
            {script_content}
            
            AI Recommendations:
            {chr(10).join(recommendations)}
            
            Enhance the script to:
            1. Improve emotional resonance and desire creation
            2. Strengthen brand alignment and luxury positioning
            3. Optimize for conversion and customer engagement
            4. Maintain the original tone and style
            5. Address all AI recommendations
            
            Return only the enhanced script content.
            """
            
            # Generate enhanced script
            response = await self.ollama_service._client.post(
                f"{self.ollama_service.base_url}/api/generate",
                json={
                    "model": self.ollama_service.model,
                    "prompt": enhancement_prompt,
                    "stream": False,
                    "options": {"temperature": 0.3}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                enhanced_content = result.get("response", "").strip()
                return enhanced_content if enhanced_content else script_content
            else:
                return script_content
                
        except Exception as e:
            logger.error(f"AI enhancement application failed: {e}")
            return script_content

    def _calculate_enhancement_potential(self, ai_analysis: Dict[str, Any]) -> float:
        """Calculate potential for further enhancement"""
        try:
            overall_score = ai_analysis.get("overall_ai_score", 0.0)
            
            # Higher potential for scripts with lower scores
            if overall_score < 0.6:
                return 0.9  # High potential
            elif overall_score < 0.8:
                return 0.6  # Medium potential
            else:
                return 0.2  # Low potential
                
        except Exception as e:
            logger.error(f"Enhancement potential calculation failed: {e}")
            return 0.5

    async def _optimize_scripts(
        self,
        scripts: List[Dict[str, Any]],
        strategy: Dict[str, Any],
        customer_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Optimize scripts using guardrail agent and quality thresholds"""
        try:
            optimized_scripts = []
            quality_threshold = strategy.get("quality_threshold", 0.8)
            
            for script in scripts:
                # Comprehensive validation
                validation_report = await self.guardrail_agent.comprehensive_validation(
                    script["content"],
                    customer_data,
                    {},
                    [],
                    None
                )
                
                # Check if script meets quality threshold
                if validation_report.get("overall_score", 0.0) >= quality_threshold:
                    script["validation_report"] = validation_report
                    script["generation_stage"] = "optimized"
                    script["final_quality_score"] = validation_report.get("overall_score", 0.0)
                    script["compliance_status"] = "approved"
                    
                    optimized_scripts.append(script)
                else:
                    # Attempt to fix compliance issues
                    fixed_script = await self._fix_compliance_issues(
                        script, validation_report, strategy
                    )
                    
                    if fixed_script:
                        optimized_scripts.append(fixed_script)
                    else:
                        # Mark as rejected if can't be fixed
                        script["compliance_status"] = "rejected"
                        script["rejection_reason"] = "Failed to meet quality threshold"
                        optimized_scripts.append(script)
            
            return optimized_scripts
            
        except Exception as e:
            logger.error(f"Script optimization failed: {e}")
            return scripts

    async def _fix_compliance_issues(
        self,
        script: Dict[str, Any],
        validation_report: Dict[str, Any],
        strategy: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Attempt to fix compliance issues in script"""
        try:
            recommendations = validation_report.get("recommendations", [])
            
            if not recommendations:
                return None
            
            # Create fix prompt
            fix_prompt = f"""
            Fix the compliance issues in this luxury sales script:
            
            Original Script:
            {script["content"]}
            
            Compliance Issues to Fix:
            {chr(10).join(recommendations)}
            
            Fix the script to address all compliance issues while maintaining:
            1. Luxury tone and sophistication
            2. Original message and intent
            3. Professional quality
            4. Brand alignment
            
            Return only the fixed script content.
            """
            
            # Generate fixed script
            response = await self.ollama_service._client.post(
                f"{self.ollama_service.base_url}/api/generate",
                json={
                    "model": self.ollama_service.model,
                    "prompt": fix_prompt,
                    "stream": False,
                    "options": {"temperature": 0.2}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                fixed_content = result.get("response", "").strip()
                
                if fixed_content:
                    # Re-validate fixed script
                    fixed_validation = await self.guardrail_agent.comprehensive_validation(
                        fixed_content,
                        {},
                        {},
                        [],
                        None
                    )
                    
                    if fixed_validation.get("overall_score", 0.0) >= strategy.get("quality_threshold", 0.8):
                        return {
                            **script,
                            "content": fixed_content,
                            "generation_stage": "fixed_and_optimized",
                            "validation_report": fixed_validation,
                            "final_quality_score": fixed_validation.get("overall_score", 0.0),
                            "compliance_status": "approved_after_fix",
                            "fixes_applied": recommendations
                        }
            
            return None
            
        except Exception as e:
            logger.error(f"Compliance issue fixing failed: {e}")
            return None

    async def _predict_performance(
        self,
        scripts: List[Dict[str, Any]],
        customer_data: Dict[str, Any],
        product_info: Dict[str, Any],
        strategy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Predict performance of generated scripts"""
        try:
            performance_predictions = []
            
            for script in scripts:
                if script.get("compliance_status") == "approved":
                    # Predict performance for approved scripts
                    prediction = await self.ai_capabilities.predictive_analytics(
                        script["content"],
                        {},  # market_context
                        {},  # historical_performance
                        customer_data.get("segment", "standard")
                    )
                    
                    performance_predictions.append({
                        "script_id": script["id"],
                        "prediction": prediction.get("data", {}),
                        "confidence": prediction.get("data", {}).get("confidence_level", 0.0)
                    })
            
            # Aggregate performance insights
            if performance_predictions:
                avg_engagement = sum(
                    p["prediction"].get("engagement_likelihood", 0.0) 
                    for p in performance_predictions
                ) / len(performance_predictions)
                
                avg_conversion = sum(
                    p["prediction"].get("conversion_probability", 0.0) 
                    for p in performance_predictions
                ) / len(performance_predictions)
                
                return {
                    "overall_performance": {
                        "average_engagement": avg_engagement,
                        "average_conversion": avg_conversion,
                        "scripts_analyzed": len(performance_predictions)
                    },
                    "individual_predictions": performance_predictions,
                    "recommendations": self._generate_performance_recommendations(performance_predictions)
                }
            else:
                return {
                    "overall_performance": {"scripts_analyzed": 0},
                    "individual_predictions": [],
                    "recommendations": ["No approved scripts to analyze"]
                }
                
        except Exception as e:
            logger.error(f"Performance prediction failed: {e}")
            return {"error": str(e)}

    def _generate_performance_recommendations(self, predictions: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on performance predictions"""
        try:
            recommendations = []
            
            if not predictions:
                return ["No performance data available for recommendations"]
            
            # Analyze engagement patterns
            engagement_scores = [p["prediction"].get("engagement_likelihood", 0.0) for p in predictions]
            avg_engagement = sum(engagement_scores) / len(engagement_scores)
            
            if avg_engagement < 0.6:
                recommendations.append("Consider enhancing emotional appeal and customer connection")
            elif avg_engagement > 0.8:
                recommendations.append("Excellent engagement potential - scripts are well-crafted")
            
            # Analyze conversion patterns
            conversion_scores = [p["prediction"].get("conversion_probability", 0.0) for p in predictions]
            avg_conversion = sum(conversion_scores) / len(conversion_scores)
            
            if avg_conversion < 0.5:
                recommendations.append("Focus on strengthening call-to-action and value proposition")
            elif avg_conversion > 0.7:
                recommendations.append("Strong conversion potential - scripts effectively drive action")
            
            # Add general recommendations
            recommendations.extend([
                "Monitor actual performance and adjust based on real customer feedback",
                "Consider A/B testing different script variations for optimization",
                "Track customer engagement metrics to validate predictions"
            ])
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Performance recommendation generation failed: {e}")
            return ["Unable to generate performance recommendations"]

    def _compile_orchestration_result(
        self,
        scripts: List[Dict[str, Any]],
        performance_insights: Dict[str, Any],
        strategy: Dict[str, Any],
        start_time: datetime
    ) -> Dict[str, Any]:
        """Compile comprehensive orchestration result"""
        try:
            generation_time = (datetime.utcnow() - start_time).total_seconds()
            
            # Calculate success metrics
            total_scripts = len(scripts)
            approved_scripts = len([s for s in scripts if s.get("compliance_status") == "approved"])
            rejected_scripts = total_scripts - approved_scripts
            
            success_rate = approved_scripts / total_scripts if total_scripts > 0 else 0.0
            
            # Calculate average quality
            quality_scores = [s.get("final_quality_score", 0.0) for s in scripts if s.get("final_quality_score")]
            avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
            
            return {
                "orchestration_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "strategy_used": strategy,
                "generation_time": generation_time,
                "scripts": scripts,
                "performance_insights": performance_insights,
                "success_metrics": {
                    "total_scripts": total_scripts,
                    "approved_scripts": approved_scripts,
                    "rejected_scripts": rejected_scripts,
                    "success_rate": success_rate,
                    "average_quality": avg_quality
                },
                "recommendations": self._generate_orchestration_recommendations(
                    scripts, performance_insights, strategy
                )
            }
            
        except Exception as e:
            logger.error(f"Orchestration result compilation failed: {e}")
            return {"error": str(e)}

    def _generate_orchestration_recommendations(
        self,
        scripts: List[Dict[str, Any]],
        performance_insights: Dict[str, Any],
        strategy: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations based on orchestration results"""
        try:
            recommendations = []
            
            # Script quality recommendations
            quality_scores = [s.get("final_quality_score", 0.0) for s in scripts if s.get("final_quality_score")]
            if quality_scores:
                avg_quality = sum(quality_scores) / len(quality_scores)
                
                if avg_quality < 0.8:
                    recommendations.append("Consider increasing quality threshold for better script standards")
                elif avg_quality > 0.95:
                    recommendations.append("Excellent quality achieved - consider optimizing for efficiency")
            
            # Performance recommendations
            if performance_insights and "overall_performance" in performance_insights:
                perf = performance_insights["overall_performance"]
                
                if perf.get("average_engagement", 0.0) < 0.7:
                    recommendations.append("Focus on improving customer engagement and emotional connection")
                
                if perf.get("average_conversion", 0.0) < 0.6:
                    recommendations.append("Strengthen conversion elements and call-to-action optimization")
            
            # Strategy recommendations
            if strategy.get("validation_strictness") == "low" and len([s for s in scripts if s.get("compliance_status") == "rejected"]) > 0:
                recommendations.append("Consider increasing validation strictness to improve script quality")
            
            # General recommendations
            recommendations.extend([
                "Monitor customer feedback and adjust generation parameters accordingly",
                "Regularly review and update orchestration strategies based on performance",
                "Consider implementing A/B testing for continuous optimization"
            ])
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Orchestration recommendation generation failed: {e}")
            return ["Unable to generate orchestration recommendations"]

    def _update_performance_tracking(
        self,
        result: Dict[str, Any],
        start_time: datetime
    ) -> None:
        """Update performance tracking metrics"""
        try:
            self.performance_tracking["orchestration_sessions"] += 1
            
            success_metrics = result.get("success_metrics", {})
            if success_metrics.get("success_rate", 0.0) > 0.8:
                self.performance_tracking["successful_generations"] += 1
            
            # Update quality improvements
            quality_scores = [s.get("final_quality_score", 0.0) for s in result.get("scripts", []) if s.get("final_quality_score")]
            if quality_scores:
                avg_quality = sum(quality_scores) / len(quality_scores)
                if avg_quality > 0.85:
                    self.performance_tracking["quality_improvements"] += 1
            
            # Update average generation time
            generation_time = result.get("generation_time", 0.0)
            current_avg = self.performance_tracking["average_generation_time"]
            total_sessions = self.performance_tracking["orchestration_sessions"]
            
            self.performance_tracking["average_generation_time"] = (
                (current_avg * (total_sessions - 1) + generation_time) / total_sessions
            )
            
            # Update success rates
            if self.performance_tracking["orchestration_sessions"] > 0:
                self.performance_tracking["adaptation_success_rate"] = (
                    self.performance_tracking["successful_generations"] / 
                    self.performance_tracking["orchestration_sessions"]
                )
            
            self.performance_tracking["last_updated"] = datetime.utcnow()
            
        except Exception as e:
            logger.error(f"Performance tracking update failed: {e}")

    def _generate_fallback_result(
        self,
        keywords: List[str],
        customer_data: Dict[str, Any],
        error_message: str
    ) -> Dict[str, Any]:
        """Generate fallback result when orchestration fails"""
        return {
            "orchestration_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "error": error_message,
            "scripts": [],
            "performance_insights": {},
            "success_metrics": {
                "total_scripts": 0,
                "approved_scripts": 0,
                "rejected_scripts": 0,
                "success_rate": 0.0,
                "average_quality": 0.0
            },
            "recommendations": [
                "Check system logs for detailed error information",
                "Verify all AI services are running correctly",
                "Consider reducing script complexity or parameters",
                "Contact system administrator for support"
            ]
        }

    async def get_orchestration_insights(self) -> Dict[str, Any]:
        """Get insights about orchestration performance and learning"""
        try:
            return {
                "performance_metrics": self.performance_tracking,
                "orchestration_strategies": self.orchestration_strategies,
                "learning_insights": await self._get_learning_insights(),
                "optimization_recommendations": self._get_optimization_recommendations()
            }
        except Exception as e:
            logger.error(f"Failed to get orchestration insights: {e}")
            return {"error": str(e)}

    async def _get_learning_insights(self) -> Dict[str, Any]:
        """Get insights from learning models"""
        try:
            return {
                "ai_capabilities_learning": self.ai_capabilities.learning_models,
                "guardrail_learning": self.guardrail_agent.learning_memory,
                "segmentation_learning": "Available in segmentation service"
            }
        except Exception as e:
            logger.error(f"Failed to get learning insights: {e}")
            return {"error": str(e)}

    def _get_optimization_recommendations(self) -> List[str]:
        """Get recommendations for system optimization"""
        try:
            recommendations = []
            
            # Performance-based recommendations
            if self.performance_tracking["average_generation_time"] > 30:
                recommendations.append("Consider optimizing AI model calls for faster generation")
            
            if self.performance_tracking["adaptation_success_rate"] < 0.7:
                recommendations.append("Review and adjust orchestration strategies for better success rates")
            
            # Quality-based recommendations
            if self.performance_tracking["quality_improvements"] < self.performance_tracking["orchestration_sessions"] * 0.5:
                recommendations.append("Focus on improving script quality standards and validation")
            
            # General recommendations
            recommendations.extend([
                "Regularly review orchestration strategies based on performance data",
                "Implement A/B testing for continuous optimization",
                "Monitor customer feedback and adjust parameters accordingly"
            ])
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Failed to get optimization recommendations: {e}")
            return ["Unable to generate optimization recommendations"]

    async def close(self):
        """Clean up resources"""
        await self.ollama_service.close()
        await self.guardrail_agent.close()
        await self.ai_capabilities.close()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
