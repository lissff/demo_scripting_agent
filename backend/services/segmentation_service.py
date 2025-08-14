import logging
import httpx
import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from models.schemas import (
    CustomerBehaviorProfile,
    CustomerSegment,
    CustomerTier,
    ProductCategory,
    ScriptTone,
    SegmentationStrategy,
    SegmentationStrategyConfig,
)
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class SegmentationService:
    """Service for applying segmentation-based scripting strategies"""

    def __init__(self):
        # Initialize Ollama client for AI-powered segmentation
        self.ollama_client = httpx.AsyncClient(timeout=30.0)
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        
        # Get available Ollama models
        self.available_models = self._get_available_models()
        
        self.strategy_configs = self._initialize_strategy_configs()
        self.behavior_patterns = self._initialize_behavior_patterns()

    def _get_available_models(self) -> List[str]:
        """Get available Ollama models for AI-powered segmentation"""
        try:
            response = self.ollama_client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models_data = response.json()
                return [model["name"] for model in models_data.get("models", [])]
            return [self.model]  # Fallback to default model
        except Exception as e:
            logger.warning(f"Failed to get Ollama models: {e}")
            return [self.model]  # Fallback to default model

    def _initialize_strategy_configs(self) -> Dict[str, SegmentationStrategyConfig]:
        """Initialize segmentation strategy configurations"""

        configs = {
            "vvip": SegmentationStrategyConfig(
                segment=CustomerSegment.VVIP,
                tier=CustomerTier.VVIP,
                primary_strategies=[
                    SegmentationStrategy.EXCLUSIVE_PREVIEW,
                    SegmentationStrategy.LIMITED_EDITION,
                    SegmentationStrategy.COLLECTION_COMPLETION,
                ],
                secondary_strategies=[
                    SegmentationStrategy.STYLE_EVOLUTION,
                    SegmentationStrategy.ICONIC_PRODUCTS,
                ],
                tone_emphasis=[ScriptTone.EXCLUSIVE, ScriptTone.SOPHISTICATED],
                product_focus=[
                    ProductCategory.HANDBAGS,
                    ProductCategory.JEWELRY,
                    ProductCategory.WATCHES,
                ],
                price_sensitivity="low",
                exclusivity_level="very_high",
                personalization_depth="very_high",
                urgency_level="none",
            ),
            "multi_timer": SegmentationStrategyConfig(
                segment=CustomerSegment.MULTI_TIMER,
                tier=CustomerTier.VIP,
                primary_strategies=[
                    SegmentationStrategy.LOYALTY_REWARDS,
                    SegmentationStrategy.COLLECTION_COMPLETION,
                    SegmentationStrategy.STYLE_EVOLUTION,
                ],
                secondary_strategies=[
                    SegmentationStrategy.EXCLUSIVE_PREVIEW,
                    SegmentationStrategy.TREND_HIGHLIGHTS,
                ],
                tone_emphasis=[ScriptTone.SOPHISTICATED, ScriptTone.PROFESSIONAL],
                product_focus=[
                    ProductCategory.HANDBAGS,
                    ProductCategory.SHOES,
                    ProductCategory.ACCESSORIES,
                ],
                price_sensitivity="medium",
                exclusivity_level="high",
                personalization_depth="high",
                urgency_level="low",
            ),
            "one_timer": SegmentationStrategyConfig(
                segment=CustomerSegment.ONE_TIMER,
                tier=CustomerTier.PREMIUM,
                primary_strategies=[
                    SegmentationStrategy.BRAND_STORY,
                    SegmentationStrategy.ICONIC_PRODUCTS,
                    SegmentationStrategy.ENTRY_LEVEL_LUXURY,
                ],
                secondary_strategies=[
                    SegmentationStrategy.TREND_HIGHLIGHTS,
                    SegmentationStrategy.ASPIRATIONAL_IMAGERY,
                ],
                tone_emphasis=[ScriptTone.EDUCATIONAL, ScriptTone.FRIENDLY],
                product_focus=[
                    ProductCategory.HANDBAGS,
                    ProductCategory.ACCESSORIES,
                    ProductCategory.PERFUMES,
                ],
                price_sensitivity="medium",
                exclusivity_level="medium",
                personalization_depth="medium",
                urgency_level="low",
            ),
            "explorer": SegmentationStrategyConfig(
                segment=CustomerSegment.EXPLORER,
                tier=CustomerTier.STANDARD,
                primary_strategies=[
                    SegmentationStrategy.TREND_HIGHLIGHTS,
                    SegmentationStrategy.ASPIRATIONAL_IMAGERY,
                    SegmentationStrategy.ACCESSIBLE_PRICE_POINTS,
                ],
                secondary_strategies=[
                    SegmentationStrategy.BRAND_STORY,
                    SegmentationStrategy.ENTRY_LEVEL_LUXURY,
                ],
                tone_emphasis=[ScriptTone.FRIENDLY, ScriptTone.EDUCATIONAL],
                product_focus=[
                    ProductCategory.ACCESSORIES,
                    ProductCategory.PERFUMES,
                    ProductCategory.HOME_DECOR,
                ],
                price_sensitivity="high",
                exclusivity_level="low",
                personalization_depth="medium",
                urgency_level="medium",
            ),
        }

        return configs

    def _initialize_behavior_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize customer behavior patterns for each segment"""

        patterns = {
            "vvip": {
                "purchase_frequency": "monthly",
                "average_order_value": 15000.0,
                "store_visits_per_month": 3,
                "online_engagement_score": 0.9,
                "event_participation_rate": 0.95,
                "loyalty_program_tier": "platinum",
                "referral_activity": 8,
                "repeat_purchase_rate": 0.95,
                "brand_advocacy_score": 0.9,
                "style_evolution_trend": "evolving",
                "trend_adoption_speed": "early_adopter",
            },
            "multi_timer": {
                "purchase_frequency": "quarterly",
                "average_order_value": 8000.0,
                "store_visits_per_month": 2,
                "online_engagement_score": 0.7,
                "event_participation_rate": 0.7,
                "loyalty_program_tier": "gold",
                "referral_activity": 4,
                "repeat_purchase_rate": 0.8,
                "brand_advocacy_score": 0.7,
                "style_evolution_trend": "evolving",
                "trend_adoption_speed": "mainstream",
            },
            "one_timer": {
                "purchase_frequency": "yearly",
                "average_order_value": 4000.0,
                "store_visits_per_month": 1,
                "online_engagement_score": 0.5,
                "event_participation_rate": 0.3,
                "loyalty_program_tier": "silver",
                "referral_activity": 1,
                "repeat_purchase_rate": 0.4,
                "brand_advocacy_score": 0.5,
                "style_evolution_trend": "conservative",
                "trend_adoption_speed": "late_adopter",
            },
            "explorer": {
                "purchase_frequency": "occasional",
                "average_order_value": 1500.0,
                "store_visits_per_month": 0.5,
                "online_engagement_score": 0.8,
                "event_participation_rate": 0.2,
                "loyalty_program_tier": "bronze",
                "referral_activity": 0,
                "repeat_purchase_rate": 0.2,
                "brand_advocacy_score": 0.3,
                "style_evolution_trend": "experimental",
                "trend_adoption_speed": "early_adopter",
            },
        }

        return patterns

    def get_segmentation_strategy(
        self, customer_segment: CustomerSegment, customer_tier: Optional[CustomerTier] = None
    ) -> SegmentationStrategyConfig:
        """Get segmentation strategy configuration for a customer"""

        segment_key = customer_segment.value

        if segment_key not in self.strategy_configs:
            logger.warning(f"Unknown customer segment: {customer_segment}, using default")
            segment_key = "one_timer"  # Default fallback

        config = self.strategy_configs[segment_key]

        # Override tier if provided
        if customer_tier:
            config.tier = customer_tier

        return config

    def analyze_customer_behavior(
        self, customer_data: Dict[str, Any], purchase_history: List[Dict[str, Any]]
    ) -> CustomerBehaviorProfile:
        """Analyze customer behavior to determine segment and tier"""

        # Calculate key metrics
        total_spend = sum(p.get("amount", 0) for p in purchase_history)
        purchase_count = len(purchase_history)
        visit_frequency = self._calculate_visit_frequency(customer_data.get("visit_dates", []))

        # Determine segment based on behavior
        segment = self._determine_segment(total_spend, purchase_count, visit_frequency)
        tier = self._determine_tier(total_spend, purchase_count)

        # Get behavior patterns for the segment
        behavior_patterns = self.behavior_patterns.get(segment.value, {})

        # Calculate engagement scores
        online_engagement = self._calculate_online_engagement(customer_data)
        event_participation = self._calculate_event_participation(customer_data)

        # Build behavior profile
        profile = CustomerBehaviorProfile(
            customer_id=customer_data.get("customer_id", ""),
            segment=segment,
            tier=tier,
            average_order_value=total_spend / max(purchase_count, 1),
            purchase_frequency=behavior_patterns.get("purchase_frequency", "yearly"),
            preferred_categories=self._extract_preferred_categories(purchase_history),
            seasonal_preferences=self._extract_seasonal_preferences(purchase_history),
            store_visits_per_month=behavior_patterns.get("store_visits_per_month", 1),
            online_engagement_score=online_engagement,
            event_participation_rate=event_participation,
            social_media_following=customer_data.get("social_media_following", False),
            loyalty_program_tier=behavior_patterns.get("loyalty_program_tier", "bronze"),
            referral_activity=customer_data.get("referral_count", 0),
            repeat_purchase_rate=behavior_patterns.get("repeat_purchase_rate", 0.3),
            brand_advocacy_score=behavior_patterns.get("brand_advocacy_score", 0.3),
            style_evolution_trend=behavior_patterns.get("style_evolution_trend", "conservative"),
            price_sensitivity=self._determine_price_sensitivity(total_spend, customer_data),
            exclusivity_preference=self._determine_exclusivity_preference(segment, total_spend),
            trend_adoption_speed=behavior_patterns.get("trend_adoption_speed", "mainstream"),
        )

        return profile

    def generate_segmentation_prompt(
        self,
        strategy_config: SegmentationStrategyConfig,
        customer_profile: CustomerBehaviorProfile,
        product_info: Dict[str, Any],
    ) -> str:
        """Generate a specialized prompt based on segmentation strategy"""

        segment = strategy_config.segment.value
        tier = strategy_config.tier.value

        # Base prompt structure
        prompt = f"""You are an expert luxury retail sales associate specializing in {segment.upper()} customers at the {tier.upper()} tier.

CUSTOMER PROFILE:
- Segment: {segment.replace('_', ' ').title()}
- Tier: {tier.upper()}
- Purchase Behavior: {customer_profile.purchase_frequency} purchases, ${customer_profile.average_order_value:,.0f} average order
- Style Evolution: {customer_profile.style_evolution_trend}
- Trend Adoption: {customer_profile.trend_adoption_speed}
- Price Sensitivity: {customer_profile.price_sensitivity}
- Exclusivity Preference: {customer_profile.exclusivity_preference}

SEGMENTATION STRATEGY:
Primary Focus: {', '.join(strategy_config.primary_strategies).replace('_', ' ').title()}
Secondary Focus: {', '.join(strategy_config.secondary_strategies).replace('_', ' ').title()}
Tone Emphasis: {', '.join(strategy_config.tone_emphasis).replace('_', ' ').title()}
Product Focus: {', '.join(strategy_config.product_focus).replace('_', ' ').title()}

PRODUCT INFORMATION:
{self._format_product_info(product_info)}

SCRIPTING REQUIREMENTS:
- Apply {strategy_config.personalization_depth} personalization
- Maintain {strategy_config.exclusivity_level} exclusivity level
- Use {strategy_config.urgency_level} urgency (if any)
- Focus on {strategy_config.primary_strategies[0].replace('_', ' ').title()} strategy

Generate a compelling sales script that:"""

        # Add strategy-specific requirements
        if strategy_config.primary_strategies:
            primary_strategy = strategy_config.primary_strategies[0]
            prompt += self._get_strategy_specific_requirements(primary_strategy)

        return prompt

    def _get_strategy_specific_requirements(self, strategy: SegmentationStrategy) -> str:
        """Get specific requirements for each strategy"""

        strategy_requirements = {
            SegmentationStrategy.EXCLUSIVE_PREVIEW: """
1. Emphasize exclusivity and limited access
2. Highlight VIP treatment and special privileges
3. Create anticipation for upcoming releases
4. Use exclusive language and insider knowledge""",
            SegmentationStrategy.LOYALTY_REWARDS: """
1. Acknowledge customer loyalty and history
2. Offer personalized rewards and benefits
3. Suggest complementary products from their collection
4. Emphasize long-term relationship value""",
            SegmentationStrategy.BRAND_STORY: """
1. Share the brand's heritage and craftsmanship
2. Connect product to brand values and history
3. Educate about quality and materials
4. Build emotional connection to the brand""",
            SegmentationStrategy.TREND_HIGHLIGHTS: """
1. Showcase current trends and innovations
2. Connect trends to customer's style preferences
3. Suggest how trends complement their existing pieces
4. Make trends accessible and approachable""",
            SegmentationStrategy.LIMITED_EDITION: """
1. Emphasize rarity and exclusivity
2. Create urgency through limited availability
3. Highlight unique features and craftsmanship
4. Position as investment and collectible""",
            SegmentationStrategy.COLLECTION_COMPLETION: """
1. Reference their existing collection
2. Suggest missing pieces and combinations
3. Show how new items enhance their collection
4. Emphasize collection value and completeness""",
            SegmentationStrategy.STYLE_EVOLUTION: """
1. Acknowledge their style journey
2. Suggest next steps in style development
3. Introduce new categories or styles
4. Support their style experimentation""",
            SegmentationStrategy.ICONIC_PRODUCTS: """
1. Highlight timeless and classic designs
2. Emphasize investment value and longevity
3. Connect to brand heritage and recognition
4. Suggest as foundation pieces""",
            SegmentationStrategy.ENTRY_LEVEL_LUXURY: """
1. Make luxury accessible and approachable
2. Focus on quality and craftsmanship
3. Suggest as gateway to higher-end pieces
4. Emphasize value and longevity""",
            SegmentationStrategy.ASPIRATIONAL_IMAGERY: """
1. Paint a picture of luxury lifestyle
2. Connect products to aspirational goals
3. Make luxury feel attainable
4. Inspire confidence and desire""",
            SegmentationStrategy.ACCESSIBLE_PRICE_POINTS: """
1. Focus on value and quality
2. Suggest entry-level luxury options
3. Emphasize affordability within luxury
4. Build confidence in luxury purchase""",
        }

        return strategy_requirements.get(strategy, "")

    def _determine_segment(
        self, total_spend: float, purchase_count: int, visit_frequency: str
    ) -> CustomerSegment:
        """Determine customer segment based on behavior metrics"""

        if total_spend >= 50000 and purchase_count >= 10 and visit_frequency == "high":
            return CustomerSegment.VVIP
        elif total_spend >= 20000 and purchase_count >= 5 and visit_frequency in ["high", "medium"]:
            return CustomerSegment.MULTI_TIMER
        elif total_spend >= 5000 and purchase_count >= 2:
            return CustomerSegment.ONE_TIMER
        else:
            return CustomerSegment.EXPLORER

    def _determine_tier(self, total_spend: float, purchase_count: int) -> CustomerTier:
        """Determine customer tier based on spending and purchase behavior"""

        if total_spend >= 50000:
            return CustomerTier.VVIP
        elif total_spend >= 20000:
            return CustomerTier.VIP
        elif total_spend >= 10000:
            return CustomerTier.PREMIUM
        elif total_spend >= 5000:
            return CustomerTier.STANDARD
        else:
            return CustomerTier.NEW

    def _calculate_visit_frequency(self, visit_dates: List[str]) -> str:
        """Calculate visit frequency based on visit dates"""

        if not visit_dates:
            return "low"

        # Count visits in last 6 months
        six_months_ago = datetime.now() - timedelta(days=180)
        recent_visits = sum(
            1 for date_str in visit_dates if datetime.fromisoformat(date_str) > six_months_ago
        )

        if recent_visits >= 6:
            return "high"
        elif recent_visits >= 3:
            return "medium"
        else:
            return "low"

    def _calculate_online_engagement(self, customer_data: Dict[str, Any]) -> float:
        """Calculate online engagement score"""

        score = 0.0

        if customer_data.get("online_purchases", 0) > 0:
            score += 0.3

        if customer_data.get("email_opens", 0) > 0:
            score += 0.2

        if customer_data.get("social_media_following", False):
            score += 0.3

        if customer_data.get("app_usage", 0) > 0:
            score += 0.2

        return min(score, 1.0)

    def _calculate_event_participation(self, customer_data: Dict[str, Any]) -> float:
        """Calculate event participation rate"""

        events_attended = len(customer_data.get("event_attendance", []))
        events_invited = customer_data.get("events_invited", 0)

        if events_invited == 0:
            return 0.0

        return min(events_attended / events_invited, 1.0)

    def _extract_preferred_categories(
        self, purchase_history: List[Dict[str, Any]]
    ) -> List[ProductCategory]:
        """Extract preferred product categories from purchase history"""

        category_counts = {}
        for purchase in purchase_history:
            category = purchase.get("category", "unknown")
            category_counts[category] = category_counts.get(category, 0) + 1

        # Return top 3 categories
        sorted_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        return [ProductCategory(cat) for cat, _ in sorted_categories[:3] if cat != "unknown"]

    def _extract_seasonal_preferences(self, purchase_history: List[Dict[str, Any]]) -> List[str]:
        """Extract seasonal preferences from purchase history"""

        seasonal_counts = {}
        for purchase in purchase_history:
            purchase_date = purchase.get("purchase_date")
            if purchase_date:
                try:
                    month = datetime.fromisoformat(purchase_date).month
                    season = self._get_season_from_month(month)
                    seasonal_counts[season] = seasonal_counts.get(season, 0) + 1
                except:
                    continue

        # Return top 2 seasons
        sorted_seasons = sorted(seasonal_counts.items(), key=lambda x: x[1], reverse=True)
        return [season for season, _ in sorted_seasons[:2]]

    def _get_season_from_month(self, month: int) -> str:
        """Get season from month number"""

        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        else:
            return "autumn"

    def _determine_price_sensitivity(
        self, total_spend: float, customer_data: Dict[str, Any]
    ) -> str:
        """Determine customer price sensitivity"""

        if total_spend >= 30000:
            return "low"
        elif total_spend >= 15000:
            return "medium"
        else:
            return "high"

    def _determine_exclusivity_preference(
        self, segment: CustomerSegment, total_spend: float
    ) -> str:
        """Determine customer exclusivity preference"""

        if segment == CustomerSegment.VVIP:
            return "very_high"
        elif segment == CustomerSegment.MULTI_TIMER:
            return "high"
        elif segment == CustomerSegment.ONE_TIMER:
            return "medium"
        else:
            return "low"

    def _format_product_info(self, product_info: Dict[str, Any]) -> str:
        """Format product information for the prompt"""

        if not product_info:
            return "Product details not specified"

        formatted = []
        for key, value in product_info.items():
            if isinstance(value, list):
                formatted.append(f"- {key}: {', '.join(map(str, value))}")
            else:
                formatted.append(f"- {key}: {value}")

        return "\n".join(formatted)

    async def ai_powered_segmentation_analysis(
        self, 
        customer_data: Dict[str, Any], 
        purchase_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Use AI to analyze customer data and provide intelligent segmentation insights"""
        try:
            # Select appropriate model for analysis
            analysis_model = self._select_model_for_analysis()
            
            # Build comprehensive prompt for AI analysis
            prompt = f"""You are an expert luxury retail customer segmentation analyst. Analyze this customer data and provide intelligent insights:

CUSTOMER DATA:
{json.dumps(customer_data, indent=2)}

PURCHASE HISTORY:
{json.dumps(purchase_history, indent=2)}

ANALYSIS REQUIREMENTS:
1. Determine optimal customer segment (vvip, multi_timer, one_timer, explorer)
2. Identify key behavioral patterns and preferences
3. Suggest personalized scripting strategies
4. Recommend product categories and price points
5. Provide tone and messaging recommendations

Respond with JSON:
{{
    "recommended_segment": "segment_name",
    "confidence_score": 0.0-1.0,
    "behavioral_insights": [list of key behaviors],
    "scripting_strategies": [list of recommended strategies],
    "product_recommendations": [list of product categories],
    "tone_recommendations": [list of recommended tones],
    "personalization_opportunities": [list of personalization ideas],
    "risk_factors": [list of potential risks],
    "optimization_suggestions": [list of improvements]
}}

ANALYSIS:"""

            # Call Ollama API
            response = await self.ollama_client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": analysis_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,  # Balanced creativity and consistency
                        "num_predict": 1000,
                        "top_k": 30,
                        "top_p": 0.8,
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = result.get("response", "").strip()
                
                # Parse JSON response
                try:
                    ai_analysis = json.loads(analysis)
                    return {
                        "success": True,
                        "ai_analysis": ai_analysis,
                        "model_used": analysis_model,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                except json.JSONDecodeError:
                    logger.warning("Failed to parse AI segmentation analysis JSON")
                    return self._fallback_segmentation_analysis(customer_data, purchase_history)
            else:
                logger.error(f"AI segmentation analysis failed: {response.status_code}")
                return self._fallback_segmentation_analysis(customer_data, purchase_history)
                
        except Exception as e:
            logger.error(f"AI segmentation analysis error: {e}")
            return self._fallback_segmentation_analysis(customer_data, purchase_history)

    def _select_model_for_analysis(self) -> str:
        """Select the best model for customer segmentation analysis"""
        if not self.available_models:
            return self.model
        
        # Prefer models good at analysis and reasoning
        preferred_models = ["llama3:latest", "mistral:latest", "gemma3:latest"]
        
        for preferred in preferred_models:
            if preferred in self.available_models:
                return preferred
        
        return self.available_models[0] if self.available_models else self.model

    def _fallback_segmentation_analysis(
        self, 
        customer_data: Dict[str, Any], 
        purchase_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Fallback segmentation analysis when AI is unavailable"""
        # Simple rule-based analysis as fallback
        annual_spend = customer_data.get("annual_spend", 0)
        customer_since = customer_data.get("customer_since", "2024-01-01")
        purchase_count = len(purchase_history)
        
        if annual_spend > 50000 and purchase_count > 10:
            segment = "vvip"
        elif annual_spend > 20000 and purchase_count > 10:
            segment = "multi_timer"
        elif annual_spend > 5000 and purchase_count > 1:
            segment = "one_timer"
        else:
            segment = "explorer"
        
        return {
            "success": False,
            "fallback_analysis": {
                "recommended_segment": segment,
                "confidence_score": 0.7,
                "reasoning": "Rule-based analysis due to AI unavailability"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
