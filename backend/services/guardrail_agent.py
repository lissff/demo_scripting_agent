import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import httpx
from models.schemas import (
    ComplianceCheck,
    CustomerSegment,
    ProductCategory,
    ScriptTone,
)
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class GuardrailAgent:
    """
    Advanced AI-powered guardrail agent for comprehensive script validation and enhancement.
    
    This agent provides multiple layers of protection:
    1. Content Safety: PII detection, inappropriate content, legal compliance
    2. Brand Alignment: Luxury tone, brand guidelines, cultural sensitivity
    3. Business Logic: Customer segment appropriateness, product alignment
    4. Quality Assurance: Readability, engagement, conversion optimization
    5. Learning & Adaptation: Continuous improvement from feedback
    """

    def __init__(self):
        self.ollama_client = httpx.AsyncClient(timeout=60.0)  # Increased timeout for LLM operations
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        
        # Get available Ollama models for specialized validation
        self.available_models = self._get_available_models()
        
        # Initialize specialized validation models
        self.validation_prompts = self._initialize_validation_prompts()
        self.risk_thresholds = self._initialize_risk_thresholds()
        self.learning_memory = self._initialize_learning_memory()

    def _get_available_models(self) -> List[str]:
        """Get available Ollama models for specialized validation"""
        try:
            response = self.ollama_client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models_data = response.json()
                return [model["name"] for model in models_data.get("models", [])]
            return [self.model]  # Fallback to default model
        except Exception as e:
            logger.warning(f"Failed to get Ollama models: {e}")
            return [self.model]  # Fallback to default model

    def _initialize_validation_prompts(self) -> Dict[str, str]:
        """Initialize specialized validation prompts for different aspects"""
        return {
            "content_safety": """
            You are a content safety expert for luxury retail. Analyze the following sales script for:
            1. Personal Information (PII) - names, emails, phone numbers, addresses
            2. Inappropriate content - offensive language, cultural insensitivity
            3. Legal compliance - false claims, misleading statements
            4. Data privacy violations
            
            Script: {script}
            
            Respond with JSON:
            {{
                "safe": boolean,
                "pii_detected": boolean,
                "inappropriate_content": boolean,
                "legal_issues": boolean,
                "risk_level": "low|medium|high|critical",
                "issues": [list of specific issues],
                "recommendations": [list of fixes]
            }}
            """,
            
            "brand_alignment": """
            You are a luxury brand expert. Evaluate this sales script for:
            1. Luxury tone consistency - sophisticated, exclusive, premium language
            2. Brand guideline adherence - values, positioning, messaging
            3. Cultural sensitivity - appropriate for diverse luxury customers
            4. Market positioning - aligns with luxury segment expectations
            
            Script: {script}
            Brand Guidelines: {brand_guidelines}
            Target Segment: {customer_segment}
            
            Respond with JSON:
            {{
                "brand_aligned": boolean,
                "luxury_tone_score": 0.0-1.0,
                "guideline_compliance": 0.0-1.0,
                "cultural_appropriateness": 0.0-1.0,
                "market_positioning": 0.0-1.0,
                "improvements": [list of enhancements]
            }}
            """,
            
            "business_logic": """
            You are a luxury retail strategist. Validate this script for:
            1. Customer segment appropriateness - matches target customer profile
            2. Product alignment - script fits the product category and features
            3. Sales effectiveness - clear call-to-action, persuasive elements
            4. Competitive positioning - differentiates from competitors
            
            Script: {script}
            Customer Data: {customer_data}
            Product Info: {product_info}
            
            Respond with JSON:
            {{
                "segment_appropriate": boolean,
                "product_aligned": boolean,
                "sales_effective": boolean,
                "competitive": boolean,
                "effectiveness_score": 0.0-1.0,
                "optimization_suggestions": [list of improvements]
            }}
            """,
            
            "quality_assurance": """
            You are a copywriting expert for luxury brands. Assess this script for:
            1. Readability - clear, engaging, easy to understand
            2. Emotional appeal - creates desire, builds connection
            3. Conversion optimization - drives action, removes objections
            4. Professional polish - grammar, flow, structure
            
            Script: {script}
            Target Length: {target_length}
            
            Respond with JSON:
            {{
                "readable": boolean,
                "emotionally_appealing": boolean,
                "conversion_optimized": boolean,
                "professionally_polished": boolean,
                "quality_score": 0.0-1.0,
                "enhancement_suggestions": [list of improvements]
            }}
            """,
            
            "learning_analysis": """
            You are an AI learning specialist. Analyze this script and feedback for:
            1. Pattern recognition - what makes scripts successful/unsuccessful
            2. Improvement opportunities - specific areas for enhancement
            3. Learning insights - new strategies and approaches
            4. Adaptation recommendations - how to improve future generations
            
            Script: {script}
            Feedback: {feedback}
            Performance Metrics: {metrics}
            
            Respond with JSON:
            {{
                "patterns_identified": [list of patterns],
                "improvement_areas": [list of areas],
                "learning_insights": [list of insights],
                "adaptation_recommendations": [list of recommendations]
            }}
            """
        }

    def _initialize_risk_thresholds(self) -> Dict[str, Dict[str, float]]:
        """Initialize risk thresholds for different validation aspects"""
        return {
            "content_safety": {
                "low": 0.0,
                "medium": 0.3,
                "high": 0.7,
                "critical": 0.9
            },
            "brand_alignment": {
                "minimum_luxury_tone": 0.7,
                "minimum_guideline_compliance": 0.8,
                "minimum_cultural_appropriateness": 0.9
            },
            "business_logic": {
                "minimum_effectiveness": 0.6,
                "minimum_segment_appropriateness": 0.8
            },
            "quality_assurance": {
                "minimum_quality": 0.7,
                "minimum_readability": 0.8
            }
        }

    def _initialize_learning_memory(self) -> Dict[str, Any]:
        """Initialize learning memory for continuous improvement"""
        return {
            "successful_patterns": [],
            "failed_patterns": [],
            "customer_preferences": {},
            "product_performance": {},
            "tone_effectiveness": {},
            "last_updated": datetime.utcnow()
        }

    async def comprehensive_validation(
        self,
        script_content: str,
        customer_data: Optional[Dict[str, Any]] = None,
        product_info: Optional[Dict[str, Any]] = None,
        brand_guidelines: Optional[List[str]] = None,
        target_length: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive validation using AI-powered analysis
        """
        try:
            logger.info("Starting comprehensive validation with Guardrail Agent")
            
            # Parallel validation across all dimensions
            validation_tasks = [
                self._validate_content_safety(script_content),
                self._validate_brand_alignment(script_content, brand_guidelines, customer_data),
                self._validate_business_logic(script_content, customer_data, product_info),
                self._validate_quality_assurance(script_content, target_length)
            ]
            
            # Execute all validations
            results = await asyncio.gather(*validation_tasks, return_exceptions=True)
            
            # Process results and generate comprehensive report
            validation_report = self._compile_validation_report(results, script_content)
            
            # Update learning memory
            await self._update_learning_memory(validation_report)
            
            logger.info(f"Comprehensive validation completed: {validation_report['overall_score']:.2f}")
            return validation_report
            
        except Exception as e:
            logger.error(f"Comprehensive validation failed: {e}")
            return self._generate_fallback_report(script_content)

    def _select_model_for_validation(self, validation_type: str) -> str:
        """Select the best model for specific validation tasks"""
        if not self.available_models:
            return self.model
        
        # Model selection strategy based on validation type
        if validation_type == "content_safety":
            # Prefer models good at content analysis
            preferred_models = ["llama3:latest", "mistral:latest", "gemma3:latest"]
        elif validation_type == "brand_alignment":
            # Prefer models good at brand/creative analysis
            preferred_models = ["llama3:latest", "gemma3:latest", "mistral:latest"]
        elif validation_type == "business_logic":
            # Prefer models good at logical analysis
            preferred_models = ["llama3:latest", "mistral:latest", "phi3:mini"]
        elif validation_type == "quality_assurance":
            # Prefer models good at creative analysis
            preferred_models = ["gemma3:latest", "llama3:latest", "mistral:latest"]
        else:
            preferred_models = ["llama3:latest", "mistral:latest", "gemma3:latest"]
        
        # Return the first available preferred model, or default
        for preferred in preferred_models:
            if preferred in self.available_models:
                return preferred
        
        return self.available_models[0] if self.available_models else self.model

    async def _validate_content_safety(self, script_content: str) -> Dict[str, Any]:
        """AI-powered content safety validation with specialized model selection"""
        try:
            # Use a model optimized for safety/content analysis
            safety_model = self._select_model_for_validation("content_safety")
            prompt = self.validation_prompts["content_safety"].format(script=script_content)
            
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": safety_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,  # Low temperature for consistent validation
                        "num_predict": 800,  # Increased for comprehensive analysis
                        "top_k": 20,
                        "top_p": 0.8,
                        "repeat_penalty": 1.1,
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = json.loads(result.get("response", "{}"))
                return {"type": "content_safety", "data": analysis, "model_used": safety_model}
            else:
                return {"type": "content_safety", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Content safety validation failed: {e}")
            return {"type": "content_safety", "error": str(e)}

    async def _validate_brand_alignment(
        self, 
        script_content: str, 
        brand_guidelines: Optional[List[str]], 
        customer_data: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """AI-powered brand alignment validation"""
        try:
            customer_segment = customer_data.get("segment", "standard") if customer_data else "standard"
            guidelines = brand_guidelines or ["luxury", "premium", "exclusive", "sophisticated"]
            
            prompt = self.validation_prompts["brand_alignment"].format(
                script=script_content,
                brand_guidelines=", ".join(guidelines),
                customer_segment=customer_segment
            )
            
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.2}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = json.loads(result.get("response", "{}"))
                return {"type": "brand_alignment", "data": analysis}
            else:
                return {"type": "brand_alignment", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Brand alignment validation failed: {e}")
            return {"type": "brand_alignment", "error": str(e)}

    async def _validate_business_logic(
        self, 
        script_content: str, 
        customer_data: Optional[Dict[str, Any]], 
        product_info: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """AI-powered business logic validation"""
        try:
            prompt = self.validation_prompts["business_logic"].format(
                script=script_content,
                customer_data=json.dumps(customer_data or {}),
                product_info=json.dumps(product_info or {})
            )
            
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.2}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = json.loads(result.get("response", "{}"))
                return {"type": "business_logic", "data": analysis}
            else:
                return {"type": "business_logic", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Business logic validation failed: {e}")
            return {"type": "business_logic", "error": str(e)}

    async def _validate_quality_assurance(
        self, 
        script_content: str, 
        target_length: Optional[int]
    ) -> Dict[str, Any]:
        """AI-powered quality assurance validation"""
        try:
            prompt = self.validation_prompts["quality_assurance"].format(
                script=script_content,
                target_length=target_length or "flexible"
            )
            
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.2}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = json.loads(result.get("response", "{}"))
                return {"type": "quality_assurance", "data": analysis}
            else:
                return {"type": "quality_assurance", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Quality assurance validation failed: {e}")
            return {"type": "quality_assurance", "error": str(e)}

    def _compile_validation_report(self, results: List[Dict[str, Any]], script_content: str) -> Dict[str, Any]:
        """Compile comprehensive validation report from all validation results"""
        report = {
            "script_id": str(uuid.uuid4()),
            "validation_timestamp": datetime.utcnow().isoformat(),
            "script_content": script_content,
            "validation_results": {},
            "overall_score": 0.0,
            "risk_level": "low",
            "recommendations": [],
            "critical_issues": [],
            "warnings": [],
            "suggestions": []
        }
        
        # Process each validation result
        for result in results:
            if isinstance(result, Exception):
                report["validation_results"][result.get("type", "unknown")] = {"error": str(result)}
                continue
                
            validation_type = result.get("type", "unknown")
            data = result.get("data", {})
            
            report["validation_results"][validation_type] = data
            
            # Extract recommendations and issues
            if isinstance(data, dict):
                if "recommendations" in data:
                    report["recommendations"].extend(data["recommendations"])
                if "issues" in data:
                    report["warnings"].extend(data["issues"])
                if "improvements" in data:
                    report["suggestions"].extend(data["improvements"])
                if "optimization_suggestions" in data:
                    report["suggestions"].extend(data["optimization_suggestions"])
                if "enhancement_suggestions" in data:
                    report["suggestions"].extend(data["enhancement_suggestions"])
        
        # Calculate overall score
        report["overall_score"] = self._calculate_overall_score(report)
        report["risk_level"] = self._determine_risk_level(report)
        
        # Prioritize recommendations
        report["recommendations"] = self._prioritize_recommendations(report["recommendations"])
        
        return report

    def _calculate_overall_score(self, report: Dict[str, Any]) -> float:
        """Calculate overall validation score"""
        scores = []
        
        for validation_type, result in report["validation_results"].items():
            if isinstance(result, dict) and "data" in result:
                data = result["data"]
                
                # Extract relevant scores based on validation type
                if validation_type == "content_safety":
                    if data.get("safe", False):
                        scores.append(1.0)
                    else:
                        risk_level = data.get("risk_level", "medium")
                        risk_scores = {"low": 0.8, "medium": 0.5, "high": 0.2, "critical": 0.0}
                        scores.append(risk_scores.get(risk_level, 0.5))
                        
                elif validation_type == "brand_alignment":
                    brand_score = (
                        data.get("luxury_tone_score", 0.0) * 0.3 +
                        data.get("guideline_compliance", 0.0) * 0.3 +
                        data.get("cultural_appropriateness", 0.0) * 0.2 +
                        data.get("market_positioning", 0.0) * 0.2
                    )
                    scores.append(brand_score)
                    
                elif validation_type == "business_logic":
                    business_score = (
                        (1.0 if data.get("segment_appropriate", False) else 0.0) * 0.3 +
                        (1.0 if data.get("product_aligned", False) else 0.0) * 0.3 +
                        data.get("effectiveness_score", 0.0) * 0.4
                    )
                    scores.append(business_score)
                    
                elif validation_type == "quality_assurance":
                    quality_score = (
                        data.get("quality_score", 0.0) * 0.4 +
                        (1.0 if data.get("readable", False) else 0.0) * 0.3 +
                        (1.0 if data.get("emotionally_appealing", False) else 0.0) * 0.3
                    )
                    scores.append(quality_score)
        
        if scores:
            return sum(scores) / len(scores)
        return 0.0

    def _determine_risk_level(self, report: Dict[str, Any]) -> str:
        """Determine overall risk level based on validation results"""
        overall_score = report.get("overall_score", 0.0)
        
        if overall_score >= 0.8:
            return "low"
        elif overall_score >= 0.6:
            return "medium"
        elif overall_score >= 0.4:
            return "high"
        else:
            return "critical"

    def _prioritize_recommendations(self, recommendations: List[str]) -> List[str]:
        """Prioritize recommendations based on importance and impact"""
        # This could be enhanced with ML-based prioritization
        priority_keywords = {
            "critical": ["remove", "fix", "critical", "urgent", "immediate"],
            "high": ["important", "significant", "major"],
            "medium": ["consider", "enhance", "improve"],
            "low": ["optional", "nice to have", "consider"]
        }
        
        prioritized = []
        
        for rec in recommendations:
            priority = "medium"  # default priority
            for level, keywords in priority_keywords.items():
                if any(keyword in rec.lower() for keyword in keywords):
                    priority = level
                    break
            
            prioritized.append({"priority": priority, "recommendation": rec})
        
        # Sort by priority
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        prioritized.sort(key=lambda x: priority_order.get(x["priority"], 4))
        
        return [item["recommendation"] for item in prioritized]

    async def _update_learning_memory(self, validation_report: Dict[str, Any]) -> None:
        """Update learning memory with validation insights"""
        try:
            # Extract patterns and insights
            patterns = []
            insights = []
            
            for validation_type, result in validation_report["validation_results"].items():
                if isinstance(result, dict) and "data" in result:
                    data = result["data"]
                    
                    # Extract patterns
                    if "patterns_identified" in data:
                        patterns.extend(data["patterns_identified"])
                    
                    # Extract insights
                    if "learning_insights" in data:
                        insights.extend(data["learning_insights"])
            
            # Update memory
            self.learning_memory["successful_patterns"].extend(patterns)
            self.learning_memory["last_updated"] = datetime.utcnow()
            
            # Limit memory size
            if len(self.learning_memory["successful_patterns"]) > 1000:
                self.learning_memory["successful_patterns"] = self.learning_memory["successful_patterns"][-500:]
                
        except Exception as e:
            logger.error(f"Failed to update learning memory: {e}")

    async def adaptive_validation(
        self,
        script_content: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Adaptive validation that learns from previous feedback and adapts thresholds
        """
        try:
            # Get historical performance for similar contexts
            historical_performance = await self._get_historical_performance(context)
            
            # Adjust thresholds based on historical data
            adjusted_thresholds = self._adjust_thresholds(historical_performance)
            
            # Perform validation with adjusted thresholds
            validation_report = await self.comprehensive_validation(
                script_content,
                context.get("customer_data"),
                context.get("product_info"),
                context.get("brand_guidelines"),
                context.get("target_length")
            )
            
            # Apply adaptive scoring
            validation_report["adaptive_score"] = self._calculate_adaptive_score(
                validation_report, historical_performance
            )
            
            return validation_report
            
        except Exception as e:
            logger.error(f"Adaptive validation failed: {e}")
            return await self.comprehensive_validation(script_content)

    async def _get_historical_performance(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get historical performance data for similar contexts"""
        # This would typically query a database
        # For now, return mock data
        return {
            "similar_scripts_success_rate": 0.75,
            "customer_segment_preferences": {},
            "product_category_performance": {},
            "tone_effectiveness": {}
        }

    def _adjust_thresholds(self, historical_performance: Dict[str, Any]) -> Dict[str, Any]:
        """Adjust validation thresholds based on historical performance"""
        adjusted = self.risk_thresholds.copy()
        
        # Adjust based on success rate
        success_rate = historical_performance.get("similar_scripts_success_rate", 0.5)
        
        if success_rate > 0.8:
            # High success rate - can be more lenient
            for category in adjusted:
                if isinstance(adjusted[category], dict):
                    for key, value in adjusted[category].items():
                        if "minimum" in key:
                            adjusted[category][key] = max(0.0, value - 0.1)
        elif success_rate < 0.6:
            # Low success rate - be more strict
            for category in adjusted:
                if isinstance(adjusted[category], dict):
                    for key, value in adjusted[category].items():
                        if "minimum" in key:
                            adjusted[category][key] = min(1.0, value + 0.1)
        
        return adjusted

    def _calculate_adaptive_score(
        self, 
        validation_report: Dict[str, Any], 
        historical_performance: Dict[str, Any]
    ) -> float:
        """Calculate adaptive score considering historical performance"""
        base_score = validation_report.get("overall_score", 0.0)
        
        # Adjust based on historical context
        success_rate = historical_performance.get("similar_scripts_success_rate", 0.5)
        
        # If historically successful, boost score slightly
        if success_rate > 0.7:
            adaptive_score = min(1.0, base_score * 1.1)
        # If historically problematic, reduce score slightly
        elif success_rate < 0.5:
            adaptive_score = max(0.0, base_score * 0.9)
        else:
            adaptive_score = base_score
        
        return round(adaptive_score, 3)

    def _generate_fallback_report(self, script_content: str) -> Dict[str, Any]:
        """Generate fallback report when validation fails"""
        return {
            "script_id": str(uuid.uuid4()),
            "validation_timestamp": datetime.utcnow().isoformat(),
            "script_content": script_content,
            "validation_results": {},
            "overall_score": 0.0,
            "risk_level": "critical",
            "recommendations": ["Validation service unavailable - manual review required"],
            "critical_issues": ["Validation service failure"],
            "warnings": [],
            "suggestions": [],
            "error": "Validation service unavailable"
        }

    async def close(self):
        """Clean up resources"""
        await self.ollama_client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
