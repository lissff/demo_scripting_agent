import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query
from models.schemas import CustomerSegment

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/segments", response_model=List[str])
async def get_customer_segments():
    """Get list of available customer segments"""

    try:
        segments = [segment.value for segment in CustomerSegment]
        logger.info(f"Retrieved {len(segments)} customer segments")
        return segments

    except Exception as e:
        logger.error(f"Failed to get customer segments: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get customer segments: {str(e)}")


@router.get("/{customer_id}/preferences", response_model=Dict[str, Any])
async def get_customer_preferences(
    customer_id: str, include_history: bool = Query(False, description="Include purchase history")
):
    """Get customer preferences and data (PII-protected)"""

    try:
        # This would typically query a CRM database
        # For now, return mock data
        mock_customer = _get_mock_customer(customer_id)

        if not mock_customer:
            raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")

        # Ensure no PII is exposed
        safe_customer_data = {
            "customer_id": mock_customer["customer_id"],
            "segment": mock_customer["segment"],
            "preferences": mock_customer["preferences"],
            "budget_range": mock_customer["budget_range"],
            "style_preferences": mock_customer["style_preferences"],
            "preferred_brands": mock_customer["preferred_brands"],
            "engagement_channel": mock_customer["engagement_channel"],
        }

        # Only include purchase history if explicitly requested and authorized
        if include_history:
            # In a real implementation, this would check user permissions
            safe_customer_data["purchase_history"] = [
                {
                    "product_category": purchase["product_category"],
                    "brand": purchase["brand"],
                    "purchase_date": purchase["purchase_date"],
                    "amount_range": purchase["amount_range"],
                }
                for purchase in mock_customer.get("purchase_history", [])
            ]

        logger.info(f"Retrieved preferences for customer {customer_id}")
        return safe_customer_data

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get customer preferences: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get customer preferences: {str(e)}")


@router.get("/{customer_id}/insights", response_model=Dict[str, Any])
async def get_customer_insights(customer_id: str):
    """Get AI-generated insights about customer preferences and behavior"""

    try:
        # This would typically use ML models to analyze customer data
        mock_customer = _get_mock_customer(customer_id)

        if not mock_customer:
            raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")

        # Generate mock insights based on customer data
        insights = _generate_customer_insights(mock_customer)

        logger.info(f"Generated insights for customer {customer_id}")
        return insights

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get customer insights: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get customer insights: {str(e)}")


@router.get("/trending/segments", response_model=Dict[str, Any])
async def get_trending_customer_segments():
    """Get trending customer segments and preferences"""

    try:
        # This would typically analyze recent customer behavior data
        trending_data = {
            "luxury_enthusiast": {
                "growth_rate": "+15%",
                "top_preferences": ["exclusivity", "heritage", "investment_value"],
                "popular_brands": ["Hermès", "Cartier", "Rolex"],
                "trending_categories": ["watches", "jewelry", "limited_editions"],
            },
            "fashion_forward": {
                "growth_rate": "+22%",
                "top_preferences": ["innovation", "trends", "brand_recognition"],
                "popular_brands": ["Gucci", "Prada", "Bottega Veneta"],
                "trending_categories": ["handbags", "shoes", "accessories"],
            },
            "classic_conservative": {
                "growth_rate": "+8%",
                "top_preferences": ["quality", "timelessness", "heritage"],
                "popular_brands": ["Louis Vuitton", "Chanel", "Tiffany & Co."],
                "trending_categories": ["handbags", "jewelry", "perfumes"],
            },
            "aspirational_luxury": {
                "growth_rate": "+18%",
                "top_preferences": ["accessibility", "quality", "brand_recognition"],
                "popular_brands": ["Coach", "Michael Kors", "Kate Spade"],
                "trending_categories": ["handbags", "accessories", "perfumes"],
            },
        }

        logger.info("Retrieved trending customer segment data")
        return trending_data

    except Exception as e:
        logger.error(f"Failed to get trending segments: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get trending segments: {str(e)}")


@router.get("/health")
async def customer_service_health():
    """Health check for customer service"""

    return {"service": "customers", "status": "healthy", "timestamp": "2025-08-13T16:45:00Z"}


def _get_mock_customer(customer_id: str) -> Optional[Dict[str, Any]]:
    """Generate mock customer data for development"""

    mock_customers = {
        "cust_001": {
            "customer_id": "cust_001",
            "segment": "luxury_enthusiast",
            "preferences": ["exclusivity", "heritage", "investment_value", "craftsmanship"],
            "purchase_history": [
                {
                    "product_category": "watches",
                    "brand": "Rolex",
                    "purchase_date": "2024-12-15",
                    "amount_range": "$10,000 - $20,000",
                },
                {
                    "product_category": "jewelry",
                    "brand": "Cartier",
                    "purchase_date": "2024-10-22",
                    "amount_range": "$5,000 - $10,000",
                },
            ],
            "engagement_channel": "in_store",
            "budget_range": "$10,000+",
            "style_preferences": ["classic", "sophisticated", "timeless"],
            "preferred_brands": ["Hermès", "Cartier", "Rolex", "Chanel"],
        },
        "cust_002": {
            "customer_id": "cust_002",
            "segment": "fashion_forward",
            "preferences": ["trends", "innovation", "brand_recognition", "style"],
            "purchase_history": [
                {
                    "product_category": "handbags",
                    "brand": "Gucci",
                    "purchase_date": "2025-01-10",
                    "amount_range": "$2,000 - $5,000",
                },
                {
                    "product_category": "shoes",
                    "brand": "Prada",
                    "purchase_date": "2024-11-05",
                    "amount_range": "$1,000 - $2,000",
                },
            ],
            "engagement_channel": "online",
            "budget_range": "$2,000 - $15,000",
            "style_preferences": ["trendy", "bold", "modern"],
            "preferred_brands": ["Gucci", "Prada", "Bottega Veneta", "Saint Laurent"],
        },
        "cust_003": {
            "customer_id": "cust_003",
            "segment": "classic_conservative",
            "preferences": ["quality", "heritage", "timelessness", "sophistication"],
            "purchase_history": [
                {
                    "product_category": "handbags",
                    "brand": "Louis Vuitton",
                    "purchase_date": "2024-09-18",
                    "amount_range": "$5,000 - $10,000",
                },
                {
                    "product_category": "jewelry",
                    "brand": "Tiffany & Co.",
                    "purchase_date": "2024-08-30",
                    "amount_range": "$5,000 - $10,000",
                },
            ],
            "engagement_channel": "in_store",
            "budget_range": "$5,000 - $20,000",
            "style_preferences": ["classic", "conservative", "elegant"],
            "preferred_brands": ["Louis Vuitton", "Chanel", "Tiffany & Co.", "Hermès"],
        },
    }

    return mock_customers.get(customer_id)


def _generate_customer_insights(customer_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate AI insights about customer preferences and behavior"""

    segment = customer_data["segment"]
    preferences = customer_data["preferences"]

    insights = {
        "customer_id": customer_data["customer_id"],
        "segment_analysis": {
            "segment": segment,
            "characteristics": _get_segment_characteristics(segment),
            "growth_potential": _assess_growth_potential(segment),
        },
        "preference_insights": {
            "primary_drivers": preferences[:3],
            "style_alignment": _analyze_style_alignment(customer_data["style_preferences"]),
            "brand_affinity": _analyze_brand_affinity(customer_data["preferred_brands"]),
        },
        "recommendations": {
            "product_categories": _recommend_product_categories(segment, preferences),
            "brands": _recommend_brands(segment, preferences),
            "engagement_strategies": _recommend_engagement_strategies(segment),
        },
        "behavioral_patterns": {
            "purchase_frequency": _analyze_purchase_frequency(
                customer_data.get("purchase_history", [])
            ),
            "price_sensitivity": _analyze_price_sensitivity(customer_data["budget_range"]),
            "seasonal_preferences": _analyze_seasonal_preferences(segment),
        },
    }

    return insights


def _get_segment_characteristics(segment: str) -> List[str]:
    """Get characteristics for a customer segment"""

    characteristics_map = {
        "luxury_enthusiast": [
            "High value consciousness",
            "Heritage appreciation",
            "Investment mindset",
        ],
        "fashion_forward": ["Trend awareness", "Style experimentation", "Brand recognition"],
        "classic_conservative": ["Quality focus", "Timeless taste", "Traditional values"],
        "aspirational_luxury": ["Value seeking", "Brand aspiration", "Entry-level luxury"],
    }

    return characteristics_map.get(segment, ["Standard luxury customer"])


def _assess_growth_potential(segment: str) -> str:
    """Assess growth potential for a customer segment"""

    potential_map = {
        "luxury_enthusiast": "High - Already high-value customer",
        "fashion_forward": "Medium-High - Trend-driven, open to new products",
        "classic_conservative": "Medium - Stable, loyal customer base",
        "aspirational_luxury": "High - Growing into higher-value segments",
    }

    return potential_map.get(segment, "Medium")


def _analyze_style_alignment(style_preferences: List[str]) -> Dict[str, Any]:
    """Analyze customer style preferences"""

    return {
        "primary_style": style_preferences[0] if style_preferences else "classic",
        "style_diversity": len(style_preferences),
        "trend_alignment": "high" if "trendy" in style_preferences else "low",
    }


def _analyze_brand_affinity(preferred_brands: List[str]) -> Dict[str, Any]:
    """Analyze customer brand preferences"""

    return {
        "brand_count": len(preferred_brands),
        "heritage_brands": len(
            [b for b in preferred_brands if b in ["Chanel", "Louis Vuitton", "Hermès"]]
        ),
        "contemporary_brands": len(
            [b for b in preferred_brands if b in ["Gucci", "Prada", "Bottega Veneta"]]
        ),
    }


def _recommend_product_categories(segment: str, preferences: List[str]) -> List[str]:
    """Recommend product categories based on segment and preferences"""

    if "exclusivity" in preferences or segment == "luxury_enthusiast":
        return ["watches", "jewelry", "limited_editions"]
    elif "trends" in preferences or segment == "fashion_forward":
        return ["handbags", "shoes", "accessories"]
    elif "heritage" in preferences or segment == "classic_conservative":
        return ["handbags", "jewelry", "perfumes"]
    else:
        return ["handbags", "accessories", "perfumes"]


def _recommend_brands(segment: str, preferences: List[str]) -> List[str]:
    """Recommend brands based on segment and preferences"""

    if segment == "luxury_enthusiast":
        return ["Hermès", "Cartier", "Rolex"]
    elif segment == "fashion_forward":
        return ["Gucci", "Prada", "Bottega Veneta"]
    elif segment == "classic_conservative":
        return ["Louis Vuitton", "Chanel", "Tiffany & Co."]
    else:
        return ["Coach", "Michael Kors", "Kate Spade"]


def _recommend_engagement_strategies(segment: str) -> List[str]:
    """Recommend engagement strategies for a customer segment"""

    if segment == "luxury_enthusiast":
        return ["Exclusive events", "Personal shopping", "Investment consultations"]
    elif segment == "fashion_forward":
        return ["Trend previews", "Social media engagement", "Style consultations"]
    elif segment == "classic_conservative":
        return ["Heritage storytelling", "Quality demonstrations", "Traditional service"]
    else:
        return ["Educational content", "Entry-level introductions", "Confidence building"]


def _analyze_purchase_frequency(purchase_history: List[Dict[str, Any]]) -> str:
    """Analyze customer purchase frequency"""

    if len(purchase_history) >= 3:
        return "High - Frequent purchaser"
    elif len(purchase_history) >= 1:
        return "Medium - Occasional purchaser"
    else:
        return "Low - New customer"


def _analyze_price_sensitivity(budget_range: str) -> str:
    """Analyze customer price sensitivity"""

    if "$10,000+" in budget_range:
        return "Low - Price insensitive"
    elif "$5,000" in budget_range:
        return "Medium - Moderate price sensitivity"
    else:
        return "High - Price conscious"


def _analyze_seasonal_preferences(segment: str) -> str:
    """Analyze customer seasonal preferences"""

    if segment == "fashion_forward":
        return "High - Seasonal collections important"
    elif segment == "luxury_enthusiast":
        return "Medium - Limited editions and exclusivity"
    else:
        return "Low - Classic, timeless pieces preferred"
