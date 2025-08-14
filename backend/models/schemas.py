from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, validator


# Enums
class ScriptTone(str, Enum):
    SOPHISTICATED = "sophisticated"
    PROFESSIONAL = "professional"
    FRIENDLY = "friendly"
    EDUCATIONAL = "educational"
    EXCLUSIVE = "exclusive"


class CustomerSegment(str, Enum):
    LUXURY_ENTHUSIAST = "luxury_enthusiast"
    FASHION_FORWARD = "fashion_forward"
    CLASSIC_CONSERVATIVE = "classic_conservative"
    ASPIRATIONAL_LUXURY = "aspirational_luxury"
    # New segmentation-based segments
    VVIP = "vvip"
    MULTI_TIMER = "multi_timer"
    ONE_TIMER = "one_timer"
    EXPLORER = "explorer"


class CustomerTier(str, Enum):
    VVIP = "vvip"
    VIP = "vip"
    PREMIUM = "premium"
    STANDARD = "standard"
    NEW = "new"


class SegmentationStrategy(str, Enum):
    EXCLUSIVE_PREVIEW = "exclusive_preview"
    LOYALTY_REWARDS = "loyalty_rewards"
    BRAND_STORY = "brand_story"
    TREND_HIGHLIGHTS = "trend_highlights"
    LIMITED_EDITION = "limited_edition"
    COLLECTION_COMPLETION = "collection_completion"
    STYLE_EVOLUTION = "style_evolution"
    ICONIC_PRODUCTS = "iconic_products"
    ENTRY_LEVEL_LUXURY = "entry_level_luxury"
    ASPIRATIONAL_IMAGERY = "aspirational_imagery"
    ACCESSIBLE_PRICE_POINTS = "accessible_price_points"


class ProductCategory(str, Enum):
    HANDBAGS = "handbags"
    SHOES = "shoes"
    JEWELRY = "jewelry"
    WATCHES = "watches"
    CLOTHING = "clothing"
    ACCESSORIES = "accessories"
    PERFUMES = "perfumes"
    HOME_DECOR = "home_decor"


class FeedbackType(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    SUGGESTION = "suggestion"


# Base Models
class BaseResponse(BaseModel):
    success: bool
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Script Generation Models
class ScriptGenerationRequest(BaseModel):
    keywords: List[str] = Field(..., description="Campaign theme, product name, customer interest")
    trends: Optional[List[str]] = Field(
        default=[], description="Seasonal collections, industry buzzwords"
    )
    product_info: Optional[Dict[str, Any]] = Field(default={}, description="Product details")
    customer_data: Optional[Dict[str, Any]] = Field(default={}, description="Customer information")
    tone: ScriptTone = Field(default=ScriptTone.SOPHISTICATED, description="Desired script tone")
    length: Optional[int] = Field(default=500, description="Target script length")
    variations: Optional[int] = Field(default=3, description="Number of script variations")


class ScriptOption(BaseModel):
    id: str
    content: str
    tone: ScriptTone
    length: int
    relevance_score: float
    compliance_score: float
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = Field(default={})


class ScriptGenerationResponse(BaseResponse):
    scripts: List[ScriptOption]
    generation_id: str
    total_variations: int
    processing_time: float


# Feedback Models
class ScriptFeedback(BaseModel):
    script_id: str
    ca_id: str
    feedback_type: FeedbackType
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    comments: Optional[str] = Field(default="", description="Qualitative feedback")
    selected: bool = Field(default=False, description="Whether this script was selected")
    customer_response: Optional[str] = Field(default="", description="Customer's reaction")
    submitted_at: datetime = Field(default_factory=datetime.utcnow)


class FeedbackResponse(BaseResponse):
    feedback_id: str
    script_id: str
    ca_id: str


# Product Models
class ProductInfo(BaseModel):
    product_id: str
    name: str
    brand: str
    category: ProductCategory
    price: float
    description: str
    features: List[str]
    materials: List[str]
    design_story: Optional[str]
    inventory_status: str
    seasonal_collection: Optional[str]
    tags: List[str] = Field(default=[])


class ProductSearchRequest(BaseModel):
    query: str
    category: Optional[ProductCategory]
    brand: Optional[str]
    price_range: Optional[tuple[float, float]]
    limit: int = Field(default=10, ge=1, le=100)


# Customer Models
class CustomerData(BaseModel):
    customer_id: str
    segment: CustomerSegment
    tier: CustomerTier
    preferences: List[str]
    purchase_history: List[Dict[str, Any]]
    engagement_channel: str
    budget_range: str
    style_preferences: List[str]
    preferred_brands: List[str]
    # New segmentation fields
    total_spend: Optional[float] = None
    visit_frequency: Optional[str] = None
    last_visit: Optional[datetime] = None
    lifetime_value: Optional[float] = None
    referral_count: Optional[int] = None
    event_attendance: Optional[List[str]] = None

    @validator("customer_id")
    def validate_customer_id(cls, v):
        # Ensure no PII is exposed
        if len(v) < 8:
            raise ValueError("Customer ID must be at least 8 characters")
        return v


class SegmentationStrategyConfig(BaseModel):
    """Configuration for segmentation-based scripting strategies"""

    segment: CustomerSegment
    tier: CustomerTier
    primary_strategies: List[SegmentationStrategy]
    secondary_strategies: List[SegmentationStrategy]
    tone_emphasis: List[ScriptTone]
    product_focus: List[ProductCategory]
    price_sensitivity: str  # "low", "medium", "high"
    exclusivity_level: str  # "very_high", "high", "medium", "low"
    personalization_depth: str  # "very_high", "high", "medium", "low"
    urgency_level: str  # "none", "low", "medium", "high"


class CustomerBehaviorProfile(BaseModel):
    """Detailed customer behavior profile for segmentation"""

    customer_id: str
    segment: CustomerSegment
    tier: CustomerTier

    # Purchase behavior
    average_order_value: float
    purchase_frequency: str  # "weekly", "monthly", "quarterly", "yearly"
    preferred_categories: List[ProductCategory]
    seasonal_preferences: List[str]

    # Engagement behavior
    store_visits_per_month: int
    online_engagement_score: float  # 0-1
    event_participation_rate: float  # 0-1
    social_media_following: bool

    # Loyalty indicators
    loyalty_program_tier: str
    referral_activity: int
    repeat_purchase_rate: float  # 0-1
    brand_advocacy_score: float  # 0-1

    # Preferences
    style_evolution_trend: str  # "conservative", "evolving", "experimental"
    price_sensitivity: str
    exclusivity_preference: str
    trend_adoption_speed: str  # "early_adopter", "mainstream", "late_adopter"


# Learning & Memory Models
class LearningMemory(BaseModel):
    id: str
    script_patterns: List[str]
    successful_elements: List[str]
    tone_preferences: Dict[str, float]
    customer_segment_insights: Dict[str, Dict[str, Any]]
    brand_guideline_adherence: Dict[str, float]
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class MemoryUpdateRequest(BaseModel):
    script_id: str
    feedback: ScriptFeedback
    customer_segment: CustomerSegment
    product_category: ProductCategory


# Compliance Models
class ComplianceCheck(BaseModel):
    script_id: str
    pii_detected: bool = False
    forbidden_words: List[str] = Field(default=[])
    tone_compliance: float
    brand_guideline_score: float
    overall_compliance: float
    checked_at: datetime = Field(default_factory=datetime.utcnow)


# Vector Database Models
class VectorRecord(BaseModel):
    id: str
    vector: List[float]
    payload: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = Field(default={})


class SimilaritySearchRequest(BaseModel):
    query_vector: List[float]
    limit: int = Field(default=10, ge=1, le=100)
    score_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    filters: Optional[Dict[str, Any]] = Field(default={})


# API Response Models
class HealthCheckResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str]
    database_status: str
    ollama_status: str


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None
