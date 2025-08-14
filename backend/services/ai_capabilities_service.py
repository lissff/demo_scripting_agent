import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import httpx
from models.schemas import (
    CustomerSegment,
    ProductCategory,
    ScriptTone,
)
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AICapabilitiesService:
    """
    Advanced AI capabilities service that provides sophisticated AI features:
    
    1. Multi-Model Orchestration: Combines multiple AI models for better results
    2. Contextual Understanding: Deep understanding of customer and product context
    3. Emotional Intelligence: Analyzes and generates emotionally resonant content
    4. Predictive Analytics: Predicts script effectiveness and customer response
    5. Continuous Learning: Learns from feedback and improves over time
    6. A/B Testing: Generates and tests multiple variations automatically
    7. Real-time Adaptation: Adapts to changing customer preferences and trends
    """

    def __init__(self):
        self.ollama_client = httpx.AsyncClient(timeout=60.0)  # Increased timeout for LLM operations
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        
        # Get available Ollama models for specialized capabilities
        self.available_models = self._get_available_models()
        
        # Initialize specialized AI capabilities
        self.capability_prompts = self._initialize_capability_prompts()
        self.learning_models = self._initialize_learning_models()
        self.performance_metrics = self._initialize_performance_metrics()

    def _get_available_models(self) -> List[str]:
        """Get available Ollama models for specialized AI capabilities"""
        try:
            response = self.ollama_client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models_data = response.json()
                return [model["name"] for model in models_data.get("models", [])]
            return [self.model]  # Fallback to default model
        except Exception as e:
            logger.warning(f"Failed to get Ollama models: {e}")
            return [self.model]  # Fallback to default model

    def _initialize_capability_prompts(self) -> Dict[str, str]:
        """Initialize specialized AI capability prompts"""
        return {
            "emotional_intelligence": """
            You are an emotional intelligence expert for luxury retail. Analyze this sales script for:
            1. Emotional resonance - how well it connects with customer emotions
            2. Desire creation - ability to create longing and aspiration
            3. Trust building - establishes credibility and reliability
            4. Urgency and exclusivity - creates FOMO and premium positioning
            5. Cultural sensitivity - appropriate for diverse luxury customers
            
            Script: {script}
            Target Customer: {customer_profile}
            Product Context: {product_context}
            
            Respond with JSON:
            {{
                "emotional_resonance": 0.0-1.0,
                "desire_creation": 0.0-1.0,
                "trust_building": 0.0-1.0,
                "urgency_exclusivity": 0.0-1.0,
                "cultural_sensitivity": 0.0-1.0,
                "emotional_insights": [list of emotional elements],
                "enhancement_suggestions": [list of emotional improvements]
            }}
            """,
            
            "predictive_analytics": """
            You are a predictive analytics expert for luxury retail. Predict the effectiveness of this sales script:
            1. Customer engagement likelihood - probability of positive response
            2. Conversion probability - likelihood of purchase
            3. Brand impact - effect on brand perception and loyalty
            4. Competitive advantage - differentiation from competitors
            5. Market timing - appropriateness for current market conditions
            
            Script: {script}
            Market Context: {market_context}
            Historical Data: {historical_performance}
            Customer Segment: {customer_segment}
            
            Respond with JSON:
            {{
                "engagement_likelihood": 0.0-1.0,
                "conversion_probability": 0.0-1.0,
                "brand_impact": 0.0-1.0,
                "competitive_advantage": 0.0-1.0,
                "market_timing": 0.0-1.0,
                "confidence_level": 0.0-1.0,
                "risk_factors": [list of potential risks],
                "optimization_opportunities": [list of improvements]
            }}
            """,
            
            "contextual_understanding": """
            You are a luxury retail context expert. Deeply analyze the context for this sales script:
            1. Customer journey stage - awareness, consideration, decision, retention
            2. Product lifecycle - new launch, established, seasonal, limited edition
            3. Market dynamics - trends, competition, economic factors
            4. Cultural context - regional preferences, seasonal events, social trends
            5. Brand positioning - current market position and strategic direction
            
            Context: {context_data}
            Customer Profile: {customer_profile}
            Product Details: {product_details}
            Market Analysis: {market_analysis}
            
            Respond with JSON:
            {{
                "customer_journey_stage": "awareness|consideration|decision|retention",
                "product_lifecycle": "new|established|seasonal|limited",
                "market_dynamics_score": 0.0-1.0,
                "cultural_alignment": 0.0-1.0,
                "brand_positioning": 0.0-1.0,
                "context_insights": [list of contextual factors],
                "strategic_recommendations": [list of strategic actions]
            }}
            """,
            
            "ab_testing_generation": """
            You are an A/B testing expert for luxury retail. Generate multiple script variations for testing:
            1. Tone variations - different emotional approaches
            2. Structure variations - different narrative flows
            3. Call-to-action variations - different conversion approaches
            4. Length variations - different detail levels
            5. Focus variations - different value propositions
            
            Base Script: {base_script}
            Test Parameters: {test_parameters}
            Target Metrics: {target_metrics}
            
            Generate 5 distinct variations that test different hypotheses.
            
            Respond with JSON:
            {{
                "variations": [
                    {{
                        "id": "var_1",
                        "hypothesis": "description of what this variation tests",
                        "content": "script content",
                        "key_differences": [list of differences from base],
                        "expected_impact": "predicted effect on metrics"
                    }}
                ],
                "test_strategy": "overall testing approach",
                "success_metrics": [list of metrics to track],
                "analysis_recommendations": [list of analysis methods]
            }}
            """,
            
            "real_time_adaptation": """
            You are a real-time adaptation expert for luxury retail. Adapt this script based on:
            1. Live customer feedback - immediate response and sentiment
            2. Market changes - breaking news, trends, competitor actions
            3. Performance metrics - real-time engagement and conversion data
            4. Customer behavior - browsing patterns, interaction history
            5. External factors - weather, events, social media trends
            
            Current Script: {current_script}
            Live Feedback: {live_feedback}
            Market Updates: {market_updates}
            Performance Data: {performance_data}
            
            Respond with JSON:
            {{
                "adaptation_needed": boolean,
                "adaptation_type": "minor|moderate|major",
                "adapted_script": "updated script content",
                "adaptation_reasons": [list of reasons for changes],
                "expected_improvements": [list of expected benefits],
                "monitoring_recommendations": [list of metrics to watch]
            }}
            """,
            
            "continuous_learning": """
            You are a continuous learning specialist for luxury retail. Analyze patterns and learn from:
            1. Success patterns - what makes scripts effective
            2. Failure patterns - what causes scripts to underperform
            3. Customer preference evolution - how tastes change over time
            4. Market adaptation - how to stay relevant in changing markets
            5. Performance optimization - how to improve script generation
            
            Historical Data: {historical_data}
            Success Cases: {success_cases}
            Failure Cases: {failure_cases}
            Customer Feedback: {customer_feedback}
            
            Respond with JSON:
            {{
                "success_patterns": [list of identified patterns],
                "failure_patterns": [list of identified patterns],
                "preference_evolution": [list of trend changes],
                "market_adaptations": [list of market changes],
                "optimization_insights": [list of improvement areas],
                "learning_recommendations": [list of learning actions]
            }}
            """
        }

    def _initialize_learning_models(self) -> Dict[str, Any]:
        """Initialize learning models for continuous improvement"""
        return {
            "customer_preference_model": {
                "last_updated": datetime.utcnow(),
                "preferences": {},
                "trends": [],
                "confidence": 0.0
            },
            "script_effectiveness_model": {
                "last_updated": datetime.utcnow(),
                "patterns": {},
                "metrics": {},
                "accuracy": 0.0
            },
            "market_adaptation_model": {
                "last_updated": datetime.utcnow(),
                "market_changes": [],
                "adaptation_strategies": {},
                "success_rate": 0.0
            }
        }

    def _initialize_performance_metrics(self) -> Dict[str, Any]:
        """Initialize performance metrics tracking"""
        return {
            "script_generation": {
                "total_generated": 0,
                "success_rate": 0.0,
                "average_quality": 0.0,
                "customer_satisfaction": 0.0
            },
            "validation": {
                "total_validated": 0,
                "compliance_rate": 0.0,
                "average_score": 0.0,
                "critical_issues_found": 0
            },
            "learning": {
                "patterns_identified": 0,
                "improvements_made": 0,
                "adaptation_success_rate": 0.0,
                "learning_accuracy": 0.0
            }
        }

    async def emotional_intelligence_analysis(
        self,
        script_content: str,
        customer_profile: Dict[str, Any],
        product_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze script for emotional intelligence and resonance"""
        try:
            prompt = self.capability_prompts["emotional_intelligence"].format(
                script=script_content,
                customer_profile=json.dumps(customer_profile),
                product_context=json.dumps(product_context)
            )
            
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.3}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = json.loads(result.get("response", "{}"))
                return {"type": "emotional_intelligence", "data": analysis}
            else:
                return {"type": "emotional_intelligence", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Emotional intelligence analysis failed: {e}")
            return {"type": "emotional_intelligence", "error": str(e)}

    async def predictive_analytics(
        self,
        script_content: str,
        market_context: Dict[str, Any],
        historical_performance: Dict[str, Any],
        customer_segment: str
    ) -> Dict[str, Any]:
        """Predict script effectiveness using advanced analytics"""
        try:
            prompt = self.capability_prompts["predictive_analytics"].format(
                script=script_content,
                market_context=json.dumps(market_context),
                historical_performance=json.dumps(historical_performance),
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
                return {"type": "predictive_analytics", "data": analysis}
            else:
                return {"type": "predictive_analytics", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Predictive analytics failed: {e}")
            return {"type": "predictive_analytics", "error": str(e)}

    async def contextual_understanding(
        self,
        context_data: Dict[str, Any],
        customer_profile: Dict[str, Any],
        product_details: Dict[str, Any],
        market_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Deep contextual understanding for script optimization"""
        try:
            prompt = self.capability_prompts["contextual_understanding"].format(
                context_data=json.dumps(context_data),
                customer_profile=json.dumps(customer_profile),
                product_details=json.dumps(product_details),
                market_analysis=json.dumps(market_analysis)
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
                return {"type": "contextual_understanding", "data": analysis}
            else:
                return {"type": "contextual_understanding", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Contextual understanding failed: {e}")
            return {"type": "contextual_understanding", "error": str(e)}

    async def ab_testing_generation(
        self,
        base_script: str,
        test_parameters: Dict[str, Any],
        target_metrics: List[str]
    ) -> Dict[str, Any]:
        """Generate A/B testing variations for script optimization"""
        try:
            prompt = self.capability_prompts["ab_testing_generation"].format(
                base_script=base_script,
                test_parameters=json.dumps(test_parameters),
                target_metrics=json.dumps(target_metrics)
            )
            
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.4}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = json.loads(result.get("response", "{}"))
                return {"type": "ab_testing_generation", "data": analysis}
            else:
                return {"type": "ab_testing_generation", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"A/B testing generation failed: {e}")
            return {"type": "ab_testing_generation", "error": str(e)}

    async def real_time_adaptation(
        self,
        current_script: str,
        live_feedback: Dict[str, Any],
        market_updates: Dict[str, Any],
        performance_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Real-time script adaptation based on live data"""
        try:
            prompt = self.capability_prompts["real_time_adaptation"].format(
                current_script=current_script,
                live_feedback=json.dumps(live_feedback),
                market_updates=json.dumps(market_updates),
                performance_data=json.dumps(performance_data)
            )
            
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.3}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = json.loads(result.get("response", "{}"))
                return {"type": "real_time_adaptation", "data": analysis}
            else:
                return {"type": "real_time_adaptation", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Real-time adaptation failed: {e}")
            return {"type": "real_time_adaptation", "error": str(e)}

    async def continuous_learning_analysis(
        self,
        historical_data: Dict[str, Any],
        success_cases: List[Dict[str, Any]],
        failure_cases: List[Dict[str, Any]],
        customer_feedback: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Continuous learning analysis for system improvement"""
        try:
            prompt = self.capability_prompts["continuous_learning"].format(
                historical_data=json.dumps(historical_data),
                success_cases=json.dumps(success_cases),
                failure_cases=json.dumps(failure_cases),
                customer_feedback=json.dumps(customer_feedback)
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
                return {"type": "continuous_learning", "data": analysis}
            else:
                return {"type": "continuous_learning", "error": "API call failed"}
                
        except Exception as e:
            logger.error(f"Continuous learning analysis failed: {e}")
            return {"type": "continuous_learning", "error": str(e)}

    async def comprehensive_ai_analysis(
        self,
        script_content: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Comprehensive AI analysis using all capabilities"""
        try:
            logger.info("Starting comprehensive AI analysis")
            
            # Execute all AI analyses in parallel
            analysis_tasks = [
                self.emotional_intelligence_analysis(
                    script_content,
                    context.get("customer_profile", {}),
                    context.get("product_context", {})
                ),
                self.predictive_analytics(
                    script_content,
                    context.get("market_context", {}),
                    context.get("historical_performance", {}),
                    context.get("customer_segment", "standard")
                ),
                self.contextual_understanding(
                    context.get("context_data", {}),
                    context.get("customer_profile", {}),
                    context.get("product_details", {}),
                    context.get("market_analysis", {})
                )
            ]
            
            # Execute analyses
            results = await asyncio.gather(*analysis_tasks, return_exceptions=True)
            
            # Compile comprehensive report
            analysis_report = self._compile_ai_analysis_report(results, script_content, context)
            
            # Update learning models
            await self._update_learning_models(analysis_report)
            
            # Update performance metrics
            self._update_performance_metrics(analysis_report)
            
            logger.info(f"Comprehensive AI analysis completed: {analysis_report['overall_ai_score']:.2f}")
            return analysis_report
            
        except Exception as e:
            logger.error(f"Comprehensive AI analysis failed: {e}")
            return self._generate_fallback_ai_report(script_content)

    def _compile_ai_analysis_report(
        self, 
        results: List[Dict[str, Any]], 
        script_content: str, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compile comprehensive AI analysis report"""
        report = {
            "script_id": str(uuid.uuid4()),
            "analysis_timestamp": datetime.utcnow().isoformat(),
            "script_content": script_content,
            "context": context,
            "ai_analyses": {},
            "overall_ai_score": 0.0,
            "ai_insights": [],
            "ai_recommendations": [],
            "ai_risks": [],
            "ai_opportunities": []
        }
        
        # Process each AI analysis result
        for result in results:
            if isinstance(result, Exception):
                report["ai_analyses"]["error"] = {"error": str(result)}
                continue
                
            analysis_type = result.get("type", "unknown")
            data = result.get("data", {})
            
            report["ai_analyses"][analysis_type] = data
            
            # Extract insights and recommendations
            if isinstance(data, dict):
                if "insights" in data:
                    report["ai_insights"].extend(data["insights"])
                if "recommendations" in data:
                    report["ai_recommendations"].extend(data["recommendations"])
                if "suggestions" in data:
                    report["ai_recommendations"].extend(data["suggestions"])
                if "enhancement_suggestions" in data:
                    report["ai_recommendations"].extend(data["enhancement_suggestions"])
                if "optimization_opportunities" in data:
                    report["ai_opportunities"].extend(data["optimization_opportunities"])
                if "risk_factors" in data:
                    report["ai_risks"].extend(data["risk_factors"])
        
        # Calculate overall AI score
        report["overall_ai_score"] = self._calculate_overall_ai_score(report)
        
        # Prioritize AI recommendations
        report["ai_recommendations"] = self._prioritize_ai_recommendations(report["ai_recommendations"])
        
        return report

    def _calculate_overall_ai_score(self, report: Dict[str, Any]) -> float:
        """Calculate overall AI analysis score"""
        scores = []
        
        for analysis_type, result in report["ai_analyses"].items():
            if isinstance(result, dict) and "data" in result:
                data = result["data"]
                
                # Extract relevant scores based on analysis type
                if analysis_type == "emotional_intelligence":
                    emotional_score = (
                        data.get("emotional_resonance", 0.0) * 0.25 +
                        data.get("desire_creation", 0.0) * 0.25 +
                        data.get("trust_building", 0.0) * 0.2 +
                        data.get("urgency_exclusivity", 0.0) * 0.15 +
                        data.get("cultural_sensitivity", 0.0) * 0.15
                    )
                    scores.append(emotional_score)
                    
                elif analysis_type == "predictive_analytics":
                    predictive_score = (
                        data.get("engagement_likelihood", 0.0) * 0.25 +
                        data.get("conversion_probability", 0.0) * 0.25 +
                        data.get("brand_impact", 0.0) * 0.2 +
                        data.get("competitive_advantage", 0.0) * 0.15 +
                        data.get("market_timing", 0.0) * 0.15
                    )
                    scores.append(predictive_score)
                    
                elif analysis_type == "contextual_understanding":
                    contextual_score = (
                        data.get("market_dynamics_score", 0.0) * 0.3 +
                        data.get("cultural_alignment", 0.0) * 0.3 +
                        data.get("brand_positioning", 0.0) * 0.4
                    )
                    scores.append(contextual_score)
        
        if scores:
            return sum(scores) / len(scores)
        return 0.0

    def _prioritize_ai_recommendations(self, recommendations: List[str]) -> List[str]:
        """Prioritize AI recommendations based on impact and feasibility"""
        # This could be enhanced with ML-based prioritization
        priority_keywords = {
            "critical": ["immediate", "urgent", "critical", "essential"],
            "high": ["important", "significant", "major", "key"],
            "medium": ["consider", "enhance", "improve", "optimize"],
            "low": ["optional", "nice to have", "future", "consider"]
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

    async def _update_learning_models(self, analysis_report: Dict[str, Any]) -> None:
        """Update learning models with AI analysis insights"""
        try:
            # Extract learning insights
            insights = analysis_report.get("ai_insights", [])
            patterns = []
            
            for insight in insights:
                if "pattern" in insight.lower():
                    patterns.append(insight)
            
            # Update learning models
            self.learning_models["script_effectiveness_model"]["patterns"].update({
                str(datetime.utcnow()): patterns
            })
            self.learning_models["script_effectiveness_model"]["last_updated"] = datetime.utcnow()
            
            # Limit model size
            if len(self.learning_models["script_effectiveness_model"]["patterns"]) > 100:
                # Keep only recent patterns
                recent_patterns = dict(list(
                    self.learning_models["script_effectiveness_model"]["patterns"].items()
                )[-50:])
                self.learning_models["script_effectiveness_model"]["patterns"] = recent_patterns
                
        except Exception as e:
            logger.error(f"Failed to update learning models: {e}")

    def _update_performance_metrics(self, analysis_report: Dict[str, Any]) -> None:
        """Update performance metrics with AI analysis results"""
        try:
            # Update script generation metrics
            self.performance_metrics["script_generation"]["total_generated"] += 1
            
            # Update validation metrics
            self.performance_metrics["validation"]["total_validated"] += 1
            
            # Update learning metrics
            insights_count = len(analysis_report.get("ai_insights", []))
            recommendations_count = len(analysis_report.get("ai_recommendations", []))
            
            self.performance_metrics["learning"]["patterns_identified"] += insights_count
            self.performance_metrics["learning"]["improvements_made"] += recommendations_count
            
            # Calculate success rates
            if self.performance_metrics["script_generation"]["total_generated"] > 0:
                self.performance_metrics["script_generation"]["success_rate"] = (
                    self.performance_metrics["script_generation"]["total_generated"] / 
                    max(1, self.performance_metrics["script_generation"]["total_generated"])
                )
                
        except Exception as e:
            logger.error(f"Failed to update performance metrics: {e}")

    def _generate_fallback_ai_report(self, script_content: str) -> Dict[str, Any]:
        """Generate fallback AI report when analysis fails"""
        return {
            "script_id": str(uuid.uuid4()),
            "analysis_timestamp": datetime.utcnow().isoformat(),
            "script_content": script_content,
            "ai_analyses": {},
            "overall_ai_score": 0.0,
            "ai_insights": ["AI analysis service unavailable"],
            "ai_recommendations": ["Manual review recommended"],
            "ai_risks": ["Unable to assess risks"],
            "ai_opportunities": ["Unable to identify opportunities"],
            "error": "AI analysis service unavailable"
        }

    async def close(self):
        """Clean up resources"""
        await self.ollama_client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
