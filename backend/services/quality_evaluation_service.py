import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import httpx
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class QualityEvaluationService:
    """
    Comprehensive AI-powered quality evaluation service for sales scripts.
    
    This service provides:
    1. Multi-dimensional quality assessment (emotional, persuasion, luxury, conversion, brand)
    2. AI-powered quality scoring using multiple models
    3. Real-time quality performance monitoring
    4. Quality improvement recommendations
    5. Adaptive quality thresholds
    6. Performance tracking and analytics
    """

    def __init__(self):
        self.ollama_client = httpx.AsyncClient(timeout=60.0)
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        
        # Get available Ollama models for specialized quality assessment
        self.available_models = self._get_available_models()
        
        # Initialize quality assessment components
        self.quality_weights = self._initialize_quality_weights()
        self.performance_monitor = QualityPerformanceMonitor()
        self.adaptive_thresholds = AdaptiveQualityThresholds()

    def _get_available_models(self) -> List[str]:
        """Get available Ollama models for specialized quality assessment"""
        try:
            # Use synchronous client for this method
            import httpx
            with httpx.Client(timeout=10.0) as client:
                response = client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    models_data = response.json()
                    return [model["name"] for model in models_data.get("models", [])]
                return [self.model]  # Fallback to default model
        except Exception as e:
            logger.warning(f"Failed to get Ollama models: {e}")
            return [self.model]  # Fallback to default model

    def _initialize_quality_weights(self) -> Dict[str, float]:
        """Initialize quality dimension weights"""
        return {
            "emotional_resonance": 0.25,      # 25% - Emotional connection is crucial
            "persuasion_effectiveness": 0.25, # 25% - Must be persuasive
            "luxury_positioning": 0.20,       # 20% - Maintain luxury standards
            "conversion_potential": 0.20,     # 20% - Drive sales
            "brand_alignment": 0.10           # 10% - Brand consistency
        }

    async def comprehensive_quality_analysis(
        self, 
        script_content: str, 
        customer_context: Optional[Dict[str, Any]] = None,
        product_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Comprehensive AI-powered quality analysis using multiple models"""
        
        try:
            logger.info(f"Starting comprehensive quality analysis for script")
            
            # Parallel quality assessment across multiple dimensions
            quality_tasks = [
                self._assess_emotional_resonance(script_content, customer_context),
                self._assess_persuasion_effectiveness(script_content, product_context),
                self._assess_luxury_positioning(script_content, customer_context),
                self._assess_conversion_potential(script_content, customer_context),
                self._assess_brand_alignment(script_content, product_context)
            ]
            
            # Execute all quality assessments in parallel
            quality_results = await asyncio.gather(*quality_tasks, return_exceptions=True)
            
            # Compile comprehensive quality report
            quality_report = self._compile_quality_report(quality_results, script_content)
            
            # Track quality performance
            await self.performance_monitor.track_script_quality(
                script_id=str(uuid.uuid4()),
                quality_scores=quality_report,
                model_used="multi_model_assessment",
                generation_time=0.0  # Will be updated by caller
            )
            
            logger.info(f"Quality analysis completed: {quality_report['overall_quality_score']:.3f}")
            return quality_report
            
        except Exception as e:
            logger.error(f"Comprehensive quality analysis failed: {e}")
            return self._generate_fallback_quality_report(script_content)

    async def get_quality_dashboard(self) -> Dict[str, Any]:
        """Generate comprehensive quality performance dashboard"""
        return await self.performance_monitor.get_quality_dashboard()

    async def generate_quality_improvements(
        self, 
        script_content: str, 
        quality_scores: Dict[str, Any],
        customer_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate AI-powered quality improvement recommendations"""
        
        try:
            # Use improvement model (llama3 or gemma3)
            improvement_model = self._select_model_for_quality_assessment("improvement_generation")
            
            context_info = ""
            if customer_context:
                context_info = f"\nCUSTOMER CONTEXT: {json.dumps(customer_context, indent=2)}"
            
            prompt = f"""You are an expert sales script optimizer. Analyze this script and provide specific improvements:

SCRIPT: {script_content}

QUALITY SCORES: {json.dumps(quality_scores, indent=2)}{context_info}

IMPROVEMENT REQUIREMENTS:
1. Identify specific areas for improvement
2. Provide concrete, actionable suggestions
3. Suggest alternative phrasings or approaches
4. Focus on emotional resonance, persuasion, and luxury positioning
5. Consider customer segment and preferences

Respond with JSON:
{{
    "improvement_areas": [
        {{
            "dimension": "emotional_resonance|persuasion|luxury_positioning|conversion_potential|brand_alignment",
            "current_score": 0.0-1.0,
            "target_score": 0.0-1.0,
            "specific_issues": [list of issues],
            "improvement_suggestions": [list of suggestions],
            "alternative_phrasing": "suggested alternative text"
        }}
    ],
    "overall_improvement_strategy": "comprehensive improvement approach",
    "priority_improvements": [list of high-priority changes],
    "estimated_quality_improvement": 0.0-1.0
}}"""

            response = await self._call_quality_model(improvement_model, prompt)
            return self._parse_quality_response(response, "improvement_recommendations")
            
        except Exception as e:
            logger.error(f"Quality improvement generation failed: {e}")
            return {
                "type": "improvement_recommendations",
                "success": False,
                "error": str(e)
            }

    async def _assess_emotional_resonance(
        self, 
        script: str, 
        customer_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Assess emotional impact and resonance using AI"""
        
        try:
            # Use emotional intelligence model (gemma3 or llama3)
            emotional_model = self._select_model_for_quality_assessment("emotional_intelligence")
            
            context_info = ""
            if customer_context:
                context_info = f"\nCUSTOMER CONTEXT: {json.dumps(customer_context, indent=2)}"
            
            prompt = f"""You are an expert in emotional psychology for luxury retail. Evaluate this sales script for emotional resonance:

SCRIPT: {script}{context_info}

EVALUATION CRITERIA:
1. Emotional Connection (0.0-1.0) - How well it connects emotionally
2. Desire Creation (0.0-1.0) - Ability to create longing and aspiration
3. Trust Building (0.0-1.0) - Establishes credibility and reliability
4. Urgency & Exclusivity (0.0-1.0) - Creates FOMO and premium positioning
5. Cultural Sensitivity (0.0-1.0) - Appropriate for diverse luxury customers

Respond with JSON:
{{
    "emotional_resonance_score": 0.0-1.0,
    "desire_creation_score": 0.0-1.0,
    "trust_building_score": 0.0-1.0,
    "urgency_exclusivity_score": 0.0-1.0,
    "cultural_sensitivity_score": 0.0-1.0,
    "overall_emotional_score": 0.0-1.0,
    "emotional_insights": [list of emotional elements],
    "improvement_suggestions": [list of emotional enhancements]
}}"""

            response = await self._call_quality_model(emotional_model, prompt)
            return self._parse_quality_response(response, "emotional_resonance")
            
        except Exception as e:
            logger.error(f"Emotional resonance assessment failed: {e}")
            return {"type": "emotional_resonance", "error": str(e)}

    async def _assess_persuasion_effectiveness(
        self, 
        script: str, 
        product_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Assess persuasion and conversion effectiveness using AI"""
        
        try:
            # Use analytical model (mistral or llama3)
            persuasion_model = self._select_model_for_quality_assessment("persuasion_analysis")
            
            context_info = ""
            if product_context:
                context_info = f"\nPRODUCT CONTEXT: {json.dumps(product_context, indent=2)}"
            
            prompt = f"""You are an expert in persuasion psychology for luxury sales. Evaluate this script for persuasion effectiveness:

SCRIPT: {script}{context_info}

EVALUATION CRITERIA:
1. Value Proposition (0.0-1.0) - Clear value demonstration
2. Social Proof (0.0-1.0) - Use of social validation
3. Scarcity & Urgency (0.0-1.0) - Creates buying urgency
4. Risk Reversal (0.0-1.0) - Addresses customer concerns
5. Call-to-Action (0.0-1.0) - Clear next steps

Respond with JSON:
{{
    "value_proposition_score": 0.0-1.0,
    "social_proof_score": 0.0-1.0,
    "scarcity_urgency_score": 0.0-1.0,
    "risk_reversal_score": 0.0-1.0,
    "call_to_action_score": 0.0-1.0,
    "overall_persuasion_score": 0.0-1.0,
    "persuasion_techniques": [list of techniques used],
    "effectiveness_insights": [list of effectiveness factors]
}}"""

            response = await self._call_quality_model(persuasion_model, prompt)
            return self._parse_quality_response(response, "persuasion_effectiveness")
            
        except Exception as e:
            logger.error(f"Persuasion effectiveness assessment failed: {e}")
            return {"type": "persuasion_effectiveness", "error": str(e)}

    async def _assess_luxury_positioning(
        self, 
        script: str, 
        customer_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Assess luxury brand positioning and exclusivity using AI"""
        
        try:
            # Use luxury specialist model (gemma3 or llama3)
            luxury_model = self._select_model_for_quality_assessment("luxury_positioning")
            
            context_info = ""
            if customer_context:
                context_info = f"\nCUSTOMER CONTEXT: {json.dumps(customer_context, indent=2)}"
            
            prompt = f"""You are an expert in luxury brand positioning. Evaluate this script for luxury positioning:

SCRIPT: {script}{context_info}

EVALUATION CRITERIA:
1. Exclusivity Language (0.0-1.0) - Use of exclusive terminology
2. Heritage & Craftsmanship (0.0-1.0) - Emphasis on quality and tradition
3. Premium Positioning (0.0-1.0) - Maintains luxury brand standards
4. Aspirational Appeal (0.0-1.0) - Creates desire for luxury lifestyle
5. Brand Consistency (0.0-1.0) - Aligns with luxury brand values

Respond with JSON:
{{
    "exclusivity_score": 0.0-1.0,
    "heritage_craftsmanship_score": 0.0-1.0,
    "premium_positioning_score": 0.0-1.0,
    "aspirational_appeal_score": 0.0-1.0,
    "brand_consistency_score": 0.0-1.0,
    "overall_luxury_score": 0.0-1.0,
    "luxury_elements": [list of luxury features],
    "positioning_insights": [list of positioning factors]
}}"""

            response = await self._call_quality_model(luxury_model, prompt)
            return self._parse_quality_response(response, "luxury_positioning")
            
        except Exception as e:
            logger.error(f"Luxury positioning assessment failed: {e}")
            return {"type": "luxury_positioning", "error": str(e)}

    async def _assess_conversion_potential(
        self, 
        script: str, 
        customer_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Assess conversion potential and sales effectiveness using AI"""
        
        try:
            # Use analytical model (mistral or llama3)
            conversion_model = self._select_model_for_quality_assessment("conversion_analysis")
            
            context_info = ""
            if customer_context:
                context_info = f"\nCUSTOMER CONTEXT: {json.dumps(customer_context, indent=2)}"
            
            prompt = f"""You are an expert in sales conversion optimization. Evaluate this script for conversion potential:

SCRIPT: {script}{context_info}

EVALUATION CRITERIA:
1. Clear Value Communication (0.0-1.0) - Customer understands the value
2. Objection Handling (0.0-1.0) - Addresses potential concerns
3. Decision Facilitation (0.0-1.0) - Makes decision-making easier
4. Urgency Creation (0.0-1.0) - Creates buying motivation
5. Risk Mitigation (0.0-1.0) - Reduces purchase risk

Respond with JSON:
{{
    "value_communication_score": 0.0-1.0,
    "objection_handling_score": 0.0-1.0,
    "decision_facilitation_score": 0.0-1.0,
    "urgency_creation_score": 0.0-1.0,
    "risk_mitigation_score": 0.0-1.0,
    "overall_conversion_score": 0.0-1.0,
    "conversion_factors": [list of conversion elements],
    "conversion_insights": [list of conversion factors]
}}"""

            response = await self._call_quality_model(conversion_model, prompt)
            return self._parse_quality_response(response, "conversion_potential")
            
        except Exception as e:
            logger.error(f"Conversion potential assessment failed: {e}")
            return {"type": "conversion_potential", "error": str(e)}

    async def _assess_brand_alignment(
        self, 
        script: str, 
        product_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Assess brand alignment and consistency using AI"""
        
        try:
            # Use brand specialist model (llama3 or gemma3)
            brand_model = self._select_model_for_quality_assessment("brand_alignment")
            
            context_info = ""
            if product_context:
                context_info = f"\nPRODUCT CONTEXT: {json.dumps(product_context, indent=2)}"
            
            prompt = f"""You are an expert in luxury brand management. Evaluate this script for brand alignment:

SCRIPT: {script}{context_info}

EVALUATION CRITERIA:
1. Brand Voice Consistency (0.0-1.0) - Matches brand personality
2. Message Alignment (0.0-1.0) - Aligns with brand values
3. Tone Appropriateness (0.0-1.0) - Appropriate for brand positioning
4. Visual Language (0.0-1.0) - Uses brand-appropriate language
5. Cultural Alignment (0.0-1.0) - Aligns with brand culture

Respond with JSON:
{{
    "brand_voice_score": 0.0-1.0,
    "message_alignment_score": 0.0-1.0,
    "tone_appropriateness_score": 0.0-1.0,
    "visual_language_score": 0.0-1.0,
    "cultural_alignment_score": 0.0-1.0,
    "overall_brand_score": 0.0-1.0,
    "brand_elements": [list of brand features],
    "alignment_insights": [list of alignment factors]
}}"""

            response = await self._call_quality_model(brand_model, prompt)
            return self._parse_quality_response(response, "brand_alignment")
            
        except Exception as e:
            logger.error(f"Brand alignment assessment failed: {e}")
            return {"type": "brand_alignment", "error": str(e)}

    def _select_model_for_quality_assessment(self, assessment_type: str) -> str:
        """Select the best model for specific quality assessment tasks"""
        if not self.available_models:
            return self.model
        
        # Model selection strategy based on assessment type
        if assessment_type == "emotional_intelligence":
            # Prefer models good at emotional understanding
            preferred_models = ["gemma3:latest", "llama3:latest", "mistral:latest"]
        elif assessment_type == "persuasion_analysis":
            # Prefer models good at logical analysis
            preferred_models = ["mistral:latest", "llama3:latest", "phi3:mini"]
        elif assessment_type == "luxury_positioning":
            # Prefer models good at creative analysis
            preferred_models = ["gemma3:latest", "llama3:latest", "mistral:latest"]
        elif assessment_type == "conversion_analysis":
            # Prefer models good at analytical thinking
            preferred_models = ["mistral:latest", "llama3:latest", "phi3:mini"]
        elif assessment_type == "brand_alignment":
            # Prefer models good at brand understanding
            preferred_models = ["llama3:latest", "gemma3:latest", "mistral:latest"]
        else:
            preferred_models = ["llama3:latest", "mistral:latest", "gemma3:latest"]
        
        # Return the first available preferred model, or default
        for preferred in preferred_models:
            if preferred in self.available_models:
                return preferred
        
        return self.available_models[0] if self.available_models else self.model

    async def _call_quality_model(self, model_name: str, prompt: str) -> Dict[str, Any]:
        """Call Ollama model for quality assessment"""
        try:
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,  # Low temperature for consistent assessment
                        "num_predict": 800,  # Sufficient for quality assessment
                        "top_k": 20,
                        "top_p": 0.8,
                        "repeat_penalty": 1.1,
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "response": result.get("response", "").strip(),
                    "model_used": model_name
                }
            else:
                return {
                    "success": False,
                    "error": f"API call failed: {response.status_code}",
                    "model_used": model_name
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "model_used": model_name
            }

    def _parse_quality_response(self, response: Dict[str, Any], assessment_type: str) -> Dict[str, Any]:
        """Parse AI quality assessment response"""
        if not response.get("success"):
            return {
                "type": assessment_type,
                "success": False,
                "error": response.get("error", "Unknown error")
            }
        
        try:
            # Parse JSON response
            content = response["response"]
            if content.startswith("```json"):
                content = content[7:-3]  # Remove markdown code blocks
            elif content.startswith("```"):
                content = content[3:-3]
            
            parsed_data = json.loads(content)
            
            return {
                "type": assessment_type,
                "success": True,
                "data": parsed_data,
                "model_used": response.get("model_used", "unknown")
            }
            
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse {assessment_type} response: {e}")
            return {
                "type": assessment_type,
                "success": False,
                "error": f"JSON parsing failed: {e}"
            }

    def _compile_quality_report(self, quality_results: List[Dict[str, Any]], script_content: str) -> Dict[str, Any]:
        """Compile comprehensive quality report from all assessments"""
        
        # Calculate overall quality score
        overall_scores = self._calculate_overall_quality_score(quality_results)
        
        # Generate quality insights
        quality_insights = self._generate_quality_insights(overall_scores, script_content)
        
        return {
            "script_content": script_content,
            "assessment_timestamp": datetime.utcnow().isoformat(),
            "overall_quality_score": overall_scores["overall_quality_score"],
            "quality_classification": overall_scores["quality_classification"],
            "dimension_scores": overall_scores["dimension_scores"],
            "weighted_breakdown": overall_scores["weighted_breakdown"],
            "quality_insights": quality_insights,
            "assessment_details": quality_results,
            "recommendations": self._generate_quality_recommendations(overall_scores, quality_results)
        }

    def _calculate_overall_quality_score(self, quality_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate weighted overall quality score"""
        
        overall_scores = {}
        weighted_total = 0.0
        
        for result in quality_results:
            if result.get("success") and "data" in result:
                dimension = result["type"]
                scores = result["data"]
                
                # Get the overall score for this dimension
                dimension_score = scores.get("overall_emotional_score") or \
                               scores.get("overall_persuasion_score") or \
                               scores.get("overall_luxury_score") or \
                               scores.get("overall_conversion_score") or \
                               scores.get("overall_brand_score") or 0.0
                
                overall_scores[dimension] = dimension_score
                
                # Apply weight
                weight = self.quality_weights.get(dimension, 0.1)
                weighted_total += dimension_score * weight
        
        # Calculate final weighted score
        final_score = min(weighted_total, 1.0)
        
        # Quality classification
        quality_class = self._classify_quality_level(final_score)
        
        return {
            "overall_quality_score": final_score,
            "quality_classification": quality_class,
            "dimension_scores": overall_scores,
            "weighted_breakdown": {
                dimension: {
                    "score": score,
                    "weight": self.quality_weights.get(dimension, 0.1),
                    "contribution": score * self.quality_weights.get(dimension, 0.1)
                }
                for dimension, score in overall_scores.items()
            }
        }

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
            return "POOR - Low quality, needs significant revision"

    def _generate_quality_insights(self, overall_scores: Dict[str, Any], script_content: str) -> List[str]:
        """Generate quality insights based on scores"""
        insights = []
        score = overall_scores["overall_quality_score"]
        
        if score >= 0.9:
            insights.append("🎯 This script demonstrates exceptional quality across all dimensions")
            insights.append("🚀 Ready for high-value customers and premium positioning")
            insights.append("✨ Excellent emotional resonance and luxury positioning")
        elif score >= 0.8:
            insights.append("✅ High-quality script with strong performance across key areas")
            insights.append("🎨 Good balance of emotional appeal and persuasion")
            insights.append("💎 Maintains luxury brand standards effectively")
        elif score >= 0.7:
            insights.append("⚠️ Acceptable quality with room for improvement")
            insights.append("🔧 Consider enhancing emotional resonance and luxury positioning")
            insights.append("📈 Focus on conversion potential and brand alignment")
        elif score >= 0.6:
            insights.append("⚠️ Script needs significant improvements")
            insights.append("🔄 Consider revising emotional appeal and persuasion elements")
            insights.append("🎯 Focus on luxury positioning and brand consistency")
        else:
            insights.append("❌ Script requires major revision")
            insights.append("🔄 Consider complete rewrite with focus on quality dimensions")
            insights.append("📚 Review luxury brand guidelines and customer preferences")
        
        return insights

    def _generate_quality_recommendations(
        self, 
        overall_scores: Dict[str, Any], 
        quality_results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate quality improvement recommendations"""
        recommendations = []
        
        for result in quality_results:
            if result.get("success") and "data" in result:
                dimension = result["type"]
                scores = result["data"]
                
                # Get improvement suggestions if available
                improvement_suggestions = scores.get("improvement_suggestions", [])
                if improvement_suggestions:
                    recommendations.append({
                        "dimension": dimension,
                        "current_score": overall_scores["dimension_scores"].get(dimension, 0.0),
                        "suggestions": improvement_suggestions,
                        "priority": "high" if overall_scores["dimension_scores"].get(dimension, 0.0) < 0.7 else "medium"
                    })
        
        return recommendations

    def _generate_fallback_quality_report(self, script_content: str) -> Dict[str, Any]:
        """Generate fallback quality report when AI assessment fails"""
        return {
            "script_content": script_content,
            "assessment_timestamp": datetime.utcnow().isoformat(),
            "overall_quality_score": 0.7,  # Default fallback score
            "quality_classification": "ACCEPTABLE - Fallback assessment due to AI unavailability",
            "dimension_scores": {
                "emotional_resonance": 0.7,
                "persuasion_effectiveness": 0.7,
                "luxury_positioning": 0.7,
                "conversion_potential": 0.7,
                "brand_alignment": 0.7
            },
            "quality_insights": ["⚠️ Using fallback quality assessment - AI evaluation unavailable"],
            "recommendations": [{"dimension": "general", "suggestions": ["Enable AI quality assessment for detailed analysis"], "priority": "high"}]
        }


class QualityPerformanceMonitor:
    """Real-time quality performance monitoring"""
    
    def __init__(self):
        self.quality_history = []
        self.performance_metrics = {
            "total_scripts_evaluated": 0,
            "average_quality_score": 0.0,
            "quality_distribution": {
                "excellent": 0,    # 0.9-1.0
                "good": 0,         # 0.8-0.89
                "acceptable": 0,   # 0.7-0.79
                "needs_improvement": 0,  # 0.6-0.69
                "poor": 0          # <0.6
            },
            "improvement_trend": [],
            "model_performance": {}
        }
    
    async def track_script_quality(
        self, 
        script_id: str, 
        quality_scores: Dict[str, Any],
        model_used: str,
        generation_time: float
    ):
        """Track individual script quality performance"""
        
        quality_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "script_id": script_id,
            "overall_score": quality_scores["overall_quality_score"],
            "quality_class": quality_scores["quality_classification"],
            "dimension_scores": quality_scores.get("dimension_scores", {}),
            "model_used": model_used,
            "generation_time": generation_time
        }
        
        self.quality_history.append(quality_entry)
        await self._update_performance_metrics(quality_entry)
        await self._analyze_quality_trends()
    
    async def _update_performance_metrics(self, quality_entry: Dict[str, Any]):
        """Update real-time performance metrics"""
        
        self.performance_metrics["total_scripts_evaluated"] += 1
        
        # Update average quality score
        current_total = self.performance_metrics["average_quality_score"] * (self.performance_metrics["total_scripts_evaluated"] - 1)
        new_total = current_total + quality_entry["overall_score"]
        self.performance_metrics["average_quality_score"] = new_total / self.performance_metrics["total_scripts_evaluated"]
        
        # Update quality distribution
        score = quality_entry["overall_score"]
        if score >= 0.9:
            self.performance_metrics["quality_distribution"]["excellent"] += 1
        elif score >= 0.8:
            self.performance_metrics["quality_distribution"]["good"] += 1
        elif score >= 0.7:
            self.performance_metrics["quality_distribution"]["acceptable"] += 1
        elif score >= 0.6:
            self.performance_metrics["quality_distribution"]["needs_improvement"] += 1
        else:
            self.performance_metrics["quality_distribution"]["poor"] += 1
        
        # Update model performance
        model = quality_entry["model_used"]
        if model not in self.performance_metrics["model_performance"]:
            self.performance_metrics["model_performance"][model] = {
                "total_scripts": 0,
                "average_score": 0.0,
                "success_rate": 0.0
            }
        
        model_metrics = self.performance_metrics["model_performance"][model]
        model_metrics["total_scripts"] += 1
        
        # Update model average score
        current_model_total = model_metrics["average_score"] * (model_metrics["total_scripts"] - 1)
        new_model_total = current_model_total + quality_entry["overall_score"]
        model_metrics["average_score"] = new_model_total / model_metrics["total_scripts"]
    
    async def _analyze_quality_trends(self):
        """Analyze quality trends over time"""
        if len(self.quality_history) < 2:
            return
        
        # Calculate trend over last 10 scripts
        recent_scores = [entry["overall_score"] for entry in self.quality_history[-10:]]
        if len(recent_scores) >= 2:
            trend = (recent_scores[-1] - recent_scores[0]) / len(recent_scores)
            
            trend_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "trend": trend,
                "scripts_analyzed": len(recent_scores),
                "average_score": sum(recent_scores) / len(recent_scores)
            }
            
            self.performance_metrics["improvement_trend"].append(trend_entry)
            
            # Keep only last 50 trend entries
            if len(self.performance_metrics["improvement_trend"]) > 50:
                self.performance_metrics["improvement_trend"] = self.performance_metrics["improvement_trend"][-50:]
    
    def _get_top_performing_models(self) -> List[Dict[str, Any]]:
        """Get top performing models by quality score"""
        model_performance = self.performance_metrics["model_performance"]
        
        # Sort models by average score
        sorted_models = sorted(
            model_performance.items(),
            key=lambda x: x[1]["average_score"],
            reverse=True
        )
        
        return [
            {
                "model": model,
                "average_score": metrics["average_score"],
                "total_scripts": metrics["total_scripts"]
            }
            for model, metrics in sorted_models[:5]  # Top 5 models
        ]
    
    def _identify_improvement_opportunities(self) -> List[str]:
        """Identify improvement opportunities based on performance data"""
        opportunities = []
        
        # Check quality distribution
        distribution = self.performance_metrics["quality_distribution"]
        total = sum(distribution.values())
        
        if total > 0:
            poor_percentage = distribution["poor"] / total * 100
            needs_improvement_percentage = distribution["needs_improvement"] / total * 100
            
            if poor_percentage > 10:
                opportunities.append(f"High percentage of poor quality scripts ({poor_percentage:.1f}%) - focus on quality improvement")
            
            if needs_improvement_percentage > 20:
                opportunities.append(f"Many scripts need improvement ({needs_improvement_percentage:.1f}%) - enhance quality standards")
        
        # Check trends
        if self.performance_metrics["improvement_trend"]:
            recent_trend = self.performance_metrics["improvement_trend"][-1]["trend"]
            if recent_trend < 0:
                opportunities.append("Quality trend is declining - review and improve quality processes")
            elif recent_trend > 0.01:
                opportunities.append("Quality is improving - maintain current processes")
        
        return opportunities
    
    async def get_quality_dashboard(self) -> Dict[str, Any]:
        """Generate comprehensive quality performance dashboard"""
        
        return {
            "overall_quality_metrics": {
                "total_scripts": self.performance_metrics["total_scripts_evaluated"],
                "average_quality_score": round(self.performance_metrics["average_quality_score"], 3),
                "quality_distribution": self.performance_metrics["quality_distribution"],
                "improvement_trend": self.performance_metrics["improvement_trend"][-5:] if self.performance_metrics["improvement_trend"] else []
            },
            "model_quality_performance": self.performance_metrics["model_performance"],
            "quality_insights": {
                "top_performing_models": self._get_top_performing_models(),
                "improvement_opportunities": self._identify_improvement_opportunities()
            },
            "recent_quality_assessments": self.quality_history[-10:] if self.quality_history else [],  # Last 10 scripts
            "dashboard_timestamp": datetime.utcnow().isoformat()
        }


class AdaptiveQualityThresholds:
    """Adaptive quality thresholds that learn and optimize"""
    
    def __init__(self):
        self.base_thresholds = {
            "excellent": 0.9,
            "good": 0.8,
            "acceptable": 0.7,
            "needs_improvement": 0.6
        }
        self.adaptive_thresholds = self.base_thresholds.copy()
        self.learning_rate = 0.01
    
    async def adjust_thresholds(self, performance_data: Dict[str, Any]):
        """Automatically adjust quality thresholds based on performance"""
        
        customer_satisfaction = performance_data.get("customer_satisfaction", 0.0)
        conversion_rate = performance_data.get("conversion_rate", 0.0)
        
        # Adjust thresholds based on business performance
        if customer_satisfaction < 4.0:  # Below target satisfaction
            # Increase quality requirements
            for threshold_type in self.adaptive_thresholds:
                self.adaptive_thresholds[threshold_type] += self.learning_rate
        
        elif customer_satisfaction > 4.5 and conversion_rate > 0.8:
            # High performance - can slightly lower thresholds for efficiency
            for threshold_type in self.adaptive_thresholds:
                self.adaptive_thresholds[threshold_type] -= self.learning_rate * 0.5
        
        # Ensure thresholds stay within reasonable bounds
        self.adaptive_thresholds = {
            k: max(0.5, min(1.0, v)) 
            for k, v in self.adaptive_thresholds.items()
        }
    
    def get_current_thresholds(self) -> Dict[str, float]:
        """Get current adaptive thresholds"""
        return self.adaptive_thresholds.copy()
    
    def reset_to_base_thresholds(self):
        """Reset thresholds to base values"""
        self.adaptive_thresholds = self.base_thresholds.copy()
