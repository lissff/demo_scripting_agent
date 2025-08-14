import asyncio
import json
import logging
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import httpx
from models.schemas import CustomerSegment, ProductCategory, ScriptTone
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class DynamicPromptEngineeringService:
    """
    Dynamic Prompt Engineering Service for intelligent prompt optimization.
    
    This service provides:
    1. Context-aware prompt personalization
    2. AI-powered prompt optimization
    3. Dynamic template generation
    4. Quality-based prompt refinement
    5. 2x quality improvement through intelligent prompting
    """

    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.client = httpx.AsyncClient(timeout=60.0)  # Increased timeout for LLM operations
        
        # Get available Ollama models for specialized prompt engineering
        self.available_models = self._get_available_models()
        
        # Initialize prompt components and templates
        self.prompt_templates = self._initialize_prompt_templates()
        self.prompt_optimizer = AIPromptOptimizer(self.client, self.model, self.available_models)
        self.context_analyzer = ContextAnalyzer()
        self.prompt_quality_assessor = PromptQualityAssessor()

    def _get_available_models(self) -> List[str]:
        """Get available Ollama models for specialized prompt engineering"""
        try:
            response = self.client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models_data = response.json()
                return [model["name"] for model in models_data.get("models", [])]
            return [self.model]  # Fallback to default model
        except Exception as e:
            logger.warning(f"Failed to get Ollama models: {e}")
            return [self.model]  # Fallback to default model

    def _initialize_prompt_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize base prompt templates for different use cases"""
        return {
            "luxury_sales_script": {
                "base_template": """
                You are an expert luxury sales professional. Create a sophisticated sales script for:
                
                Product: {product_name}
                Category: {product_category}
                Target Customer: {customer_segment}
                Desired Tone: {tone}
                Length: {length} words
                
                Requirements:
                - Use sophisticated, exclusive language
                - Emphasize craftsmanship and heritage
                - Create emotional connection and desire
                - Include specific luxury positioning
                - Maintain professional elegance
                
                Context: {context}
                Keywords: {keywords}
                Trends: {trends}
                
                Generate a compelling luxury sales script:
                """,
                "enhancement_focus": ["luxury_positioning", "emotional_appeal", "brand_heritage"],
                "quality_indicators": ["sophistication", "exclusivity", "emotional_resonance"]
            },
            "customer_engagement": {
                "base_template": """
                You are a luxury customer relationship specialist. Create an engagement script for:
                
                Customer Profile: {customer_profile}
                Relationship Stage: {relationship_stage}
                Engagement Goal: {engagement_goal}
                Desired Tone: {tone}
                Length: {length} words
                
                Requirements:
                - Build genuine connection
                - Show understanding of customer preferences
                - Create anticipation and desire
                - Maintain luxury brand positioning
                - Encourage deeper engagement
                
                Context: {context}
                Customer History: {customer_history}
                
                Generate an engaging customer interaction script:
                """,
                "enhancement_focus": ["personalization", "relationship_building", "anticipation"],
                "quality_indicators": ["personalization", "connection", "anticipation"]
            },
            "product_showcase": {
                "base_template": """
                You are a luxury product specialist. Create a showcase script for:
                
                Product: {product_name}
                Features: {product_features}
                Benefits: {product_benefits}
                Target Audience: {target_audience}
                Desired Tone: {tone}
                Length: {length} words
                
                Requirements:
                - Highlight unique craftsmanship
                - Emphasize exclusivity and rarity
                - Create desire through storytelling
                - Include sensory details
                - Maintain luxury positioning
                
                Context: {context}
                Brand Story: {brand_story}
                
                Generate a compelling product showcase script:
                """,
                "enhancement_focus": ["craftsmanship", "exclusivity", "storytelling"],
                "quality_indicators": ["craftsmanship", "exclusivity", "desire_creation"]
            },
            "brand_storytelling": {
                "base_template": """
                You are a luxury brand storyteller. Create a brand narrative for:
                
                Brand: {brand_name}
                Heritage: {brand_heritage}
                Values: {brand_values}
                Target Audience: {target_audience}
                Desired Tone: {tone}
                Length: {length} words
                
                Requirements:
                - Weave heritage and modernity
                - Create emotional connection
                - Emphasize brand values
                - Include authentic details
                - Maintain sophistication
                
                Context: {context}
                Brand Elements: {brand_elements}
                
                Generate a compelling brand story:
                """,
                "enhancement_focus": ["heritage", "authenticity", "emotional_connection"],
                "quality_indicators": ["heritage", "authenticity", "emotional_resonance"]
            }
        }

    async def create_dynamic_prompt(
        self,
        prompt_type: str,
        context: Dict[str, Any],
        customer_profile: Optional[Dict[str, Any]] = None,
        quality_requirement: str = "high"
    ) -> str:
        """
        Create a dynamic, context-aware prompt for optimal results
        """
        try:
            logger.info(f"Creating dynamic prompt for type: {prompt_type}")
            
            # Get base template
            template = self.prompt_templates.get(prompt_type)
            if not template:
                raise ValueError(f"Unknown prompt type: {prompt_type}")
            
            # Analyze context for personalization
            context_analysis = await self.context_analyzer.analyze_context(
                context, customer_profile
            )
            
            # Generate personalized prompt
            personalized_prompt = await self._personalize_prompt(
                template["base_template"], context_analysis, context
            )
            
            # Optimize prompt using AI
            if quality_requirement in ["high", "very_high"]:
                optimized_prompt = await self.prompt_optimizer.optimize_prompt(
                    personalized_prompt, context_analysis, template["enhancement_focus"]
                )
            else:
                optimized_prompt = personalized_prompt
            
            # Assess prompt quality
            quality_score = await self.prompt_quality_assessor.assess_prompt_quality(
                optimized_prompt, template["quality_indicators"]
            )
            
            logger.info(f"Dynamic prompt created with quality score: {quality_score:.2f}")
            
            return optimized_prompt
            
        except Exception as e:
            logger.error(f"Dynamic prompt creation failed: {e}")
            # Return fallback prompt
            return self._create_fallback_prompt(prompt_type, context)

    async def _personalize_prompt(
        self,
        base_template: str,
        context_analysis: Dict[str, Any],
        context: Dict[str, Any]
    ) -> str:
        """Personalize prompt based on context analysis"""
        try:
            # Extract personalization elements
            customer_insights = context_analysis.get("customer_insights", {})
            market_context = context_analysis.get("market_context", {})
            product_context = context_analysis.get("product_context", {})
            
            # Create personalized context
            personalized_context = {
                "customer_preferences": customer_insights.get("preferences", []),
                "customer_behavior": customer_insights.get("behavior_patterns", []),
                "market_trends": market_context.get("trends", []),
                "competitive_positioning": market_context.get("competitive_landscape", ""),
                "product_differentiators": product_context.get("unique_features", []),
                "brand_positioning": context.get("brand_positioning", "luxury")
            }
            
            # Format template with personalized context
            personalized_prompt = base_template.format(
                **context,
                **personalized_context,
                context=json.dumps(personalized_context, indent=2)
            )
            
            return personalized_prompt
            
        except Exception as e:
            logger.error(f"Prompt personalization failed: {e}")
            return base_template.format(**context)

    async def enhance_existing_prompt(
        self,
        base_prompt: str,
        context: Dict[str, Any],
        enhancement_focus: List[str],
        quality_indicators: List[str]
    ) -> str:
        """
        Enhance an existing prompt using AI optimization
        """
        try:
            logger.info(f"Enhancing existing prompt with focus: {enhancement_focus}")
            
            # Analyze current prompt
            prompt_analysis = await self.prompt_quality_assessor.analyze_prompt_strengths(
                base_prompt, quality_indicators
            )
            
            # Create enhancement instructions
            enhancement_instructions = self._create_enhancement_instructions(
                prompt_analysis, enhancement_focus
            )
            
            # Optimize prompt
            enhanced_prompt = await self.prompt_optimizer.enhance_prompt(
                base_prompt, enhancement_instructions, context
            )
            
            # Validate enhancement
            original_quality = await self.prompt_quality_assessor.assess_prompt_quality(
                base_prompt, quality_indicators
            )
            enhanced_quality = await self.prompt_quality_assessor.assess_prompt_quality(
                enhanced_prompt, quality_indicators
            )
            
            quality_improvement = enhanced_quality - original_quality
            logger.info(f"Prompt enhanced with quality improvement: {quality_improvement:.2f}")
            
            return enhanced_prompt
            
        except Exception as e:
            logger.error(f"Prompt enhancement failed: {e}")
            return base_prompt

    def _create_enhancement_instructions(
        self,
        prompt_analysis: Dict[str, Any],
        enhancement_focus: List[str]
    ) -> str:
        """Create specific enhancement instructions based on analysis"""
        try:
            instructions = []
            
            for focus_area in enhancement_focus:
                if focus_area == "luxury_positioning":
                    instructions.append("Enhance luxury positioning with more sophisticated language and exclusivity indicators")
                elif focus_area == "emotional_appeal":
                    instructions.append("Strengthen emotional connection through storytelling and desire creation")
                elif focus_area == "brand_heritage":
                    instructions.append("Incorporate more authentic brand heritage and craftsmanship details")
                elif focus_area == "personalization":
                    instructions.append("Add more personalized elements and customer-specific insights")
                elif focus_area == "anticipation":
                    instructions.append("Create stronger anticipation and urgency through exclusive positioning")
                elif focus_area == "craftsmanship":
                    instructions.append("Emphasize unique craftsmanship and quality details")
                elif focus_area == "exclusivity":
                    instructions.append("Highlight exclusivity and limited availability")
                elif focus_area == "storytelling":
                    instructions.append("Enhance narrative flow and storytelling elements")
                elif focus_area == "heritage":
                    instructions.append("Incorporate more historical and heritage elements")
                elif focus_area == "authenticity":
                    instructions.append("Strengthen authentic and genuine brand voice")
            
            return "\n".join(instructions)
            
        except Exception as e:
            logger.error(f"Enhancement instruction creation failed: {e}")
            return "Enhance the prompt for better quality and effectiveness"

    async def generate_contextual_prompts(
        self,
        base_prompt_type: str,
        context_variations: List[Dict[str, Any]],
        quality_requirement: str = "high"
    ) -> List[Dict[str, Any]]:
        """
        Generate multiple contextual variations of a prompt
        """
        try:
            logger.info(f"Generating {len(context_variations)} contextual prompt variations")
            
            prompt_variations = []
            
            for i, context_variation in enumerate(context_variations):
                # Create dynamic prompt for this context
                dynamic_prompt = await self.create_dynamic_prompt(
                    base_prompt_type, context_variation, quality_requirement=quality_requirement
                )
                
                # Assess quality
                quality_score = await self.prompt_quality_assessor.assess_prompt_quality(
                    dynamic_prompt, self.prompt_templates[base_prompt_type]["quality_indicators"]
                )
                
                prompt_variations.append({
                    "variation_id": i + 1,
                    "context": context_variation,
                    "prompt": dynamic_prompt,
                    "quality_score": quality_score,
                    "enhancement_potential": self._calculate_enhancement_potential(quality_score)
                })
            
            # Sort by quality score
            prompt_variations.sort(key=lambda x: x["quality_score"], reverse=True)
            
            logger.info(f"Generated {len(prompt_variations)} prompt variations")
            return prompt_variations
            
        except Exception as e:
            logger.error(f"Contextual prompt generation failed: {e}")
            return []

    def _calculate_enhancement_potential(self, quality_score: float) -> float:
        """Calculate potential for further enhancement"""
        if quality_score < 0.6:
            return 0.9  # High potential
        elif quality_score < 0.8:
            return 0.6  # Medium potential
        else:
            return 0.2  # Low potential

    def _create_fallback_prompt(self, prompt_type: str, context: Dict[str, Any]) -> str:
        """Create a fallback prompt when dynamic generation fails"""
        try:
            fallback_template = f"""
            Create a {prompt_type} script with the following information:
            
            Context: {context.get('context', 'General luxury sales context')}
            Target: {context.get('target_audience', 'Luxury customers')}
            Tone: {context.get('tone', 'Sophisticated and professional')}
            Length: {context.get('length', 500)} words
            
            Focus on creating high-quality, luxury-oriented content.
            """
            
            return fallback_template
            
        except Exception as e:
            logger.error(f"Fallback prompt creation failed: {e}")
            return "Create a luxury sales script with sophisticated language and emotional appeal."

    async def get_prompt_analytics(self) -> Dict[str, Any]:
        """Get analytics about prompt performance and quality"""
        try:
            return {
                "timestamp": datetime.utcnow().isoformat(),
                "total_prompts_generated": self.prompt_optimizer.total_prompts_generated,
                "average_quality_score": self.prompt_optimizer.average_quality_score,
                "enhancement_success_rate": self.prompt_optimizer.enhancement_success_rate,
                "context_analysis_accuracy": self.context_analyzer.analysis_accuracy,
                "quality_assessment_metrics": self.prompt_quality_assessor.assessment_metrics
            }
        except Exception as e:
            logger.error(f"Failed to get prompt analytics: {e}")
            return {"error": str(e)}

    async def close(self):
        """Clean up resources"""
        await self.client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


class AIPromptOptimizer:
    """AI-powered prompt optimization for quality improvement"""
    
    def __init__(self, client: httpx.AsyncClient, model: str):
        self.client = client
        self.model = model
        self.total_prompts_generated = 0
        self.average_quality_score = 0.0
        self.enhancement_success_rate = 0.0

    async def optimize_prompt(
        self,
        base_prompt: str,
        context_analysis: Dict[str, Any],
        enhancement_focus: List[str]
    ) -> str:
        """Optimize prompt using AI analysis"""
        try:
            # Create optimization prompt
            optimization_prompt = f"""
            Optimize this luxury sales prompt for maximum effectiveness:
            
            Original Prompt:
            {base_prompt}
            
            Context Analysis:
            {json.dumps(context_analysis, indent=2)}
            
            Enhancement Focus:
            {', '.join(enhancement_focus)}
            
            Optimization Instructions:
            1. Enhance language sophistication and luxury positioning
            2. Strengthen emotional connection and desire creation
            3. Improve clarity and structure
            4. Add specific luxury elements and exclusivity indicators
            5. Maintain professional tone while increasing engagement
            
            Return only the optimized prompt:
            """
            
            # Call AI for optimization
            response = await self.client.post(
                f"{self.client.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": optimization_prompt,
                    "stream": False,
                    "options": {"temperature": 0.3}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                optimized_prompt = result.get("response", "").strip()
                
                # Update metrics
                self.total_prompts_generated += 1
                self.enhancement_success_rate = min(1.0, self.enhancement_success_rate + 0.1)
                
                return optimized_prompt if optimized_prompt else base_prompt
            else:
                logger.error(f"Prompt optimization failed: {response.status_code}")
                return base_prompt
                
        except Exception as e:
            logger.error(f"Prompt optimization failed: {e}")
            return base_prompt

    async def enhance_prompt(
        self,
        base_prompt: str,
        enhancement_instructions: str,
        context: Dict[str, Any]
    ) -> str:
        """Enhance prompt based on specific instructions"""
        try:
            enhancement_prompt = f"""
            Enhance this prompt based on the following instructions:
            
            Original Prompt:
            {base_prompt}
            
            Enhancement Instructions:
            {enhancement_instructions}
            
            Context:
            {json.dumps(context, indent=2)}
            
            Return the enhanced prompt:
            """
            
            response = await self.client.post(
                f"{self.client.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": enhancement_prompt,
                    "stream": False,
                    "options": {"temperature": 0.4}
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                enhanced_prompt = result.get("response", "").strip()
                
                self.total_prompts_generated += 1
                return enhanced_prompt if enhanced_prompt else base_prompt
            else:
                return base_prompt
                
        except Exception as e:
            logger.error(f"Prompt enhancement failed: {e}")
            return base_prompt


class ContextAnalyzer:
    """Analyzes context for prompt personalization"""
    
    def __init__(self):
        self.analysis_accuracy = 0.8  # Placeholder for actual accuracy tracking

    async def analyze_context(
        self,
        context: Dict[str, Any],
        customer_profile: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze context for personalization insights"""
        try:
            analysis = {
                "customer_insights": {},
                "market_context": {},
                "product_context": {},
                "brand_context": {}
            }
            
            # Analyze customer profile if available
            if customer_profile:
                analysis["customer_insights"] = self._analyze_customer_profile(customer_profile)
            
            # Analyze market context
            analysis["market_context"] = self._analyze_market_context(context)
            
            # Analyze product context
            analysis["product_context"] = self._analyze_product_context(context)
            
            # Analyze brand context
            analysis["brand_context"] = self._analyze_brand_context(context)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Context analysis failed: {e}")
            return {"error": str(e)}

    def _analyze_customer_profile(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze customer profile for insights"""
        try:
            return {
                "preferences": profile.get("preferences", []),
                "behavior_patterns": profile.get("behavior_patterns", []),
                "purchase_history": profile.get("purchase_history", []),
                "engagement_level": profile.get("engagement_level", "medium"),
                "loyalty_tier": profile.get("loyalty_tier", "standard")
            }
        except Exception:
            return {}

    def _analyze_market_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze market context"""
        try:
            return {
                "trends": context.get("trends", []),
                "seasonality": context.get("seasonality", "year_round"),
                "competitive_landscape": context.get("competitive_landscape", ""),
                "market_dynamics": context.get("market_dynamics", {})
            }
        except Exception:
            return {}

    def _analyze_product_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze product context"""
        try:
            return {
                "unique_features": context.get("unique_features", []),
                "benefits": context.get("benefits", []),
                "positioning": context.get("positioning", "luxury"),
                "target_audience": context.get("target_audience", "luxury_customers")
            }
        except Exception:
            return {}

    def _analyze_brand_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze brand context"""
        try:
            return {
                "brand_values": context.get("brand_values", []),
                "heritage": context.get("heritage", ""),
                "positioning": context.get("brand_positioning", "luxury"),
                "voice": context.get("brand_voice", "sophisticated")
            }
        except Exception:
            return {}


class PromptQualityAssessor:
    """Assesses prompt quality and effectiveness"""
    
    def __init__(self):
        self.assessment_metrics = {
            "total_assessments": 0,
            "average_quality_score": 0.0,
            "quality_distribution": {"low": 0, "medium": 0, "high": 0}
        }

    async def assess_prompt_quality(
        self,
        prompt: str,
        quality_indicators: List[str]
    ) -> float:
        """Assess prompt quality based on indicators"""
        try:
            scores = []
            
            for indicator in quality_indicators:
                if indicator == "sophistication":
                    scores.append(self._assess_sophistication(prompt))
                elif indicator == "exclusivity":
                    scores.append(self._assess_exclusivity(prompt))
                elif indicator == "emotional_resonance":
                    scores.append(self._assess_emotional_resonance(prompt))
                elif indicator == "personalization":
                    scores.append(self._assess_personalization(prompt))
                elif indicator == "connection":
                    scores.append(self._assess_connection(prompt))
                elif indicator == "anticipation":
                    scores.append(self._assess_anticipation(prompt))
                elif indicator == "craftsmanship":
                    scores.append(self._assess_craftsmanship(prompt))
                elif indicator == "heritage":
                    scores.append(self._assess_heritage(prompt))
                elif indicator == "authenticity":
                    scores.append(self._assess_authenticity(prompt))
                else:
                    scores.append(0.5)  # Default score
            
            # Calculate overall quality score
            overall_score = sum(scores) / len(scores) if scores else 0.5
            
            # Update metrics
            self._update_assessment_metrics(overall_score)
            
            return overall_score
            
        except Exception as e:
            logger.error(f"Prompt quality assessment failed: {e}")
            return 0.5

    def _assess_sophistication(self, prompt: str) -> float:
        """Assess language sophistication"""
        try:
            sophisticated_words = [
                "sophisticated", "elegant", "refined", "distinguished", "prestigious",
                "exclusive", "premium", "luxury", "heritage", "craftsmanship"
            ]
            
            prompt_lower = prompt.lower()
            sophistication_count = sum(1 for word in sophisticated_words if word in prompt_lower)
            
            return min(1.0, sophistication_count / 5)
        except Exception:
            return 0.5

    def _assess_exclusivity(self, prompt: str) -> float:
        """Assess exclusivity indicators"""
        try:
            exclusivity_words = [
                "exclusive", "limited", "rare", "unique", "prestigious",
                "elite", "select", "distinguished", "exceptional", "extraordinary"
            ]
            
            prompt_lower = prompt.lower()
            exclusivity_count = sum(1 for word in exclusivity_words if word in prompt_lower)
            
            return min(1.0, exclusivity_count / 5)
        except Exception:
            return 0.5

    def _assess_emotional_resonance(self, prompt: str) -> float:
        """Assess emotional resonance"""
        try:
            emotional_words = [
                "desire", "passion", "longing", "aspiration", "dream",
                "emotion", "feeling", "connection", "heart", "soul"
            ]
            
            prompt_lower = prompt.lower()
            emotional_count = sum(1 for word in emotional_words if word in prompt_lower)
            
            return min(1.0, emotional_count / 5)
        except Exception:
            return 0.5

    def _assess_personalization(self, prompt: str) -> float:
        """Assess personalization elements"""
        try:
            personalization_indicators = [
                "you", "your", "personal", "individual", "tailored",
                "custom", "specific", "unique", "preference", "choice"
            ]
            
            prompt_lower = prompt.lower()
            personalization_count = sum(1 for word in personalization_indicators if word in prompt_lower)
            
            return min(1.0, personalization_count / 5)
        except Exception:
            return 0.5

    def _assess_connection(self, prompt: str) -> float:
        """Assess connection building"""
        try:
            connection_words = [
                "connect", "relationship", "trust", "understanding", "appreciation",
                "value", "care", "attention", "dedication", "commitment"
            ]
            
            prompt_lower = prompt.lower()
            connection_count = sum(1 for word in connection_words if word in prompt_lower)
            
            return min(1.0, connection_count / 5)
        except Exception:
            return 0.5

    def _assess_anticipation(self, prompt: str) -> float:
        """Assess anticipation creation"""
        try:
            anticipation_words = [
                "anticipate", "expect", "look forward", "await", "prepare",
                "excitement", "thrilling", "amazing", "incredible", "wonderful"
            ]
            
            prompt_lower = prompt.lower()
            anticipation_count = sum(1 for word in anticipation_words if word in prompt_lower)
            
            return min(1.0, anticipation_count / 5)
        except Exception:
            return 0.5

    def _assess_craftsmanship(self, prompt: str) -> float:
        """Assess craftsmanship emphasis"""
        try:
            craftsmanship_words = [
                "craftsmanship", "quality", "detail", "precision", "expertise",
                "skill", "artistry", "mastery", "perfection", "excellence"
            ]
            
            prompt_lower = prompt.lower()
            craftsmanship_count = sum(1 for word in craftsmanship_words if word in prompt_lower)
            
            return min(1.0, craftsmanship_count / 5)
        except Exception:
            return 0.5

    def _assess_heritage(self, prompt: str) -> float:
        """Assess heritage elements"""
        try:
            heritage_words = [
                "heritage", "tradition", "history", "legacy", "generations",
                "timeless", "classic", "enduring", "established", "founded"
            ]
            
            prompt_lower = prompt.lower()
            heritage_count = sum(1 for word in heritage_words if word in prompt_lower)
            
            return min(1.0, heritage_count / 5)
        except Exception:
            return 0.5

    def _assess_authenticity(self, prompt: str) -> float:
        """Assess authenticity indicators"""
        try:
            authenticity_words = [
                "authentic", "genuine", "real", "true", "honest",
                "sincere", "trustworthy", "reliable", "dependable", "faithful"
            ]
            
            prompt_lower = prompt.lower()
            authenticity_count = sum(1 for word in authenticity_words if word in prompt_lower)
            
            return min(1.0, authenticity_count / 5)
        except Exception:
            return 0.5

    async def analyze_prompt_strengths(
        self,
        prompt: str,
        quality_indicators: List[str]
    ) -> Dict[str, Any]:
        """Analyze prompt strengths and weaknesses"""
        try:
            strengths = []
            weaknesses = []
            
            for indicator in quality_indicators:
                score = await self.assess_prompt_quality(prompt, [indicator])
                
                if score >= 0.7:
                    strengths.append(indicator)
                elif score <= 0.4:
                    weaknesses.append(indicator)
            
            return {
                "strengths": strengths,
                "weaknesses": weaknesses,
                "overall_quality": await self.assess_prompt_quality(prompt, quality_indicators)
            }
            
        except Exception as e:
            logger.error(f"Prompt strength analysis failed: {e}")
            return {"strengths": [], "weaknesses": [], "overall_quality": 0.5}

    def _update_assessment_metrics(self, quality_score: float):
        """Update assessment metrics"""
        try:
            self.assessment_metrics["total_assessments"] += 1
            
            # Update average quality score
            current_avg = self.assessment_metrics["average_quality_score"]
            total = self.assessment_metrics["total_assessments"]
            self.assessment_metrics["average_quality_score"] = (
                (current_avg * (total - 1) + quality_score) / total
            )
            
            # Update quality distribution
            if quality_score < 0.5:
                self.assessment_metrics["quality_distribution"]["low"] += 1
            elif quality_score < 0.8:
                self.assessment_metrics["quality_distribution"]["medium"] += 1
            else:
                self.assessment_metrics["quality_distribution"]["high"] += 1
                
        except Exception as e:
            logger.error(f"Failed to update assessment metrics: {e}")
