import logging
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, HTTPException, Query
from models.schemas import ProductCategory, ProductInfo, ProductSearchRequest

logger = logging.getLogger(__name__)

router = APIRouter()


# Dependency injection
async def get_http_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=30.0)


@router.get("/", response_model=List[ProductInfo])
async def get_products(
    category: Optional[ProductCategory] = Query(None, description="Filter by product category"),
    brand: Optional[str] = Query(None, description="Filter by brand"),
    limit: int = Query(20, ge=1, le=100, description="Number of products to return"),
    offset: int = Query(0, ge=0, description="Number of products to skip"),
):
    """Get list of products with optional filtering"""

    try:
        # This would typically query a product database
        # For now, return mock data
        mock_products = _get_mock_products()

        # Apply filters
        if category:
            mock_products = [p for p in mock_products if p["category"] == category.value]

        if brand:
            mock_products = [p for p in mock_products if p["brand"].lower() == brand.lower()]

        # Apply pagination
        mock_products = mock_products[offset : offset + limit]

        # Convert to ProductInfo objects
        products = []
        for product_data in mock_products:
            try:
                product = ProductInfo(**product_data)
                products.append(product)
            except Exception as e:
                logger.warning(f"Failed to parse product data: {e}")
                continue

        logger.info(f"Retrieved {len(products)} products")
        return products

    except Exception as e:
        logger.error(f"Failed to get products: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get products: {str(e)}")


@router.get("/{product_id}", response_model=ProductInfo)
async def get_product(product_id: str):
    """Get detailed information about a specific product"""

    try:
        # This would typically query a product database
        mock_products = _get_mock_products()

        product_data = next((p for p in mock_products if p["product_id"] == product_id), None)

        if not product_data:
            raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

        product = ProductInfo(**product_data)
        logger.info(f"Retrieved product {product_id}")
        return product

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get product {product_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get product: {str(e)}")


@router.post("/search", response_model=List[ProductInfo])
async def search_products(request: ProductSearchRequest, limit: int = Query(20, ge=1, le=100)):
    """Search products based on query and filters"""

    try:
        # This would typically use a search engine or database search
        mock_products = _get_mock_products()

        # Simple text search
        query_lower = request.query.lower()
        matching_products = []

        for product_data in mock_products:
            # Search in name, description, and tags
            searchable_text = (
                product_data["name"].lower()
                + " "
                + product_data["description"].lower()
                + " "
                + " ".join(product_data.get("tags", [])).lower()
            )

            if query_lower in searchable_text:
                matching_products.append(product_data)

        # Apply additional filters
        if request.category:
            matching_products = [
                p for p in matching_products if p["category"] == request.category.value
            ]

        if request.brand:
            matching_products = [
                p for p in matching_products if p["brand"].lower() == request.brand.lower()
            ]

        if request.price_range:
            min_price, max_price = request.price_range
            matching_products = [
                p for p in matching_products if min_price <= p["price"] <= max_price
            ]

        # Apply limit
        matching_products = matching_products[:limit]

        # Convert to ProductInfo objects
        products = []
        for product_data in matching_products:
            try:
                product = ProductInfo(**product_data)
                products.append(product)
            except Exception as e:
                logger.warning(f"Failed to parse product data: {e}")
                continue

        logger.info(f"Search returned {len(products)} products for query: {request.query}")
        return products

    except Exception as e:
        logger.error(f"Product search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Product search failed: {str(e)}")


@router.get("/categories", response_model=List[str])
async def get_product_categories():
    """Get list of available product categories"""

    try:
        categories = [category.value for category in ProductCategory]
        logger.info(f"Retrieved {len(categories)} product categories")
        return categories

    except Exception as e:
        logger.error(f"Failed to get product categories: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get product categories: {str(e)}")


@router.get("/brands", response_model=List[str])
async def get_brands():
    """Get list of available brands"""

    try:
        # This would typically query a database
        brands = [
            "Chanel",
            "Louis Vuitton",
            "Hermès",
            "Gucci",
            "Prada",
            "Cartier",
            "Rolex",
            "Tiffany & Co.",
        ]
        logger.info(f"Retrieved {len(brands)} brands")
        return brands

    except Exception as e:
        logger.error(f"Failed to get brands: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get brands: {str(e)}")


@router.get("/trending", response_model=List[ProductInfo])
async def get_trending_products(
    limit: int = Query(10, ge=1, le=50), category: Optional[ProductCategory] = None
):
    """Get trending products based on recent activity"""

    try:
        # This would typically analyze recent sales, views, or social media mentions
        mock_products = _get_mock_products()

        # Filter by category if specified
        if category:
            mock_products = [p for p in mock_products if p["category"] == category.value]

        # For now, just return the first N products
        trending_products = mock_products[:limit]

        # Convert to ProductInfo objects
        products = []
        for product_data in trending_products:
            try:
                product = ProductInfo(**product_data)
                products.append(product)
            except Exception as e:
                logger.warning(f"Failed to parse product data: {e}")
                continue

        logger.info(f"Retrieved {len(products)} trending products")
        return products

    except Exception as e:
        logger.error(f"Failed to get trending products: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get trending products: {str(e)}")


@router.get("/health")
async def product_service_health():
    """Health check for product service"""

    return {"service": "products", "status": "healthy", "timestamp": "2025-08-13T16:45:00Z"}


def _get_mock_products() -> List[Dict[str, Any]]:
    """Generate mock product data for development"""

    return [
        {
            "product_id": "prod_001",
            "name": "Classic Flap Bag",
            "brand": "Chanel",
            "category": "handbags",
            "price": 8500.0,
            "description": "The iconic Classic Flap Bag, handcrafted in France using the finest materials",
            "features": ["Handcrafted", "Timeless Design", "Premium Materials"],
            "materials": ["Lambskin", "Gold-plated hardware"],
            "design_story": "Created by Coco Chanel in 1955, this bag revolutionized women's fashion",
            "inventory_status": "In Stock",
            "seasonal_collection": "Classic",
            "tags": ["iconic", "timeless", "luxury", "heritage"],
        },
        {
            "product_id": "prod_002",
            "name": "Speedy 30",
            "brand": "Louis Vuitton",
            "category": "handbags",
            "price": 1450.0,
            "description": "The iconic Speedy bag, perfect for everyday luxury",
            "features": ["Monogram Canvas", "Versatile", "Durable"],
            "materials": ["Monogram Canvas", "Vachetta leather"],
            "design_story": "Originally designed as a travel bag in 1930",
            "inventory_status": "Limited Stock",
            "seasonal_collection": "Classic",
            "tags": ["monogram", "versatile", "travel", "everyday"],
        },
        {
            "product_id": "prod_003",
            "name": "Love Bracelet",
            "brand": "Cartier",
            "category": "jewelry",
            "price": 6500.0,
            "description": "The iconic Love bracelet, a symbol of eternal love",
            "features": ["18K Gold", "Screw mechanism", "Iconic design"],
            "materials": ["18K Yellow Gold"],
            "design_story": "Designed by Aldo Cipullo in 1969",
            "inventory_status": "In Stock",
            "seasonal_collection": "Classic",
            "tags": ["iconic", "love", "gold", "eternal"],
        },
        {
            "product_id": "prod_004",
            "name": "Submariner Date",
            "brand": "Rolex",
            "category": "watches",
            "price": 10500.0,
            "description": "The legendary diving watch, a symbol of adventure and precision",
            "features": ["Waterproof", "Chronometer", "Rotating bezel"],
            "materials": ["Oystersteel", "Ceramic"],
            "design_story": "Introduced in 1953, the first watch waterproof to 100m",
            "inventory_status": "Pre-order",
            "seasonal_collection": "Classic",
            "tags": ["diving", "adventure", "precision", "legendary"],
        },
        {
            "product_id": "prod_005",
            "name": "Diamond Studs",
            "brand": "Tiffany & Co.",
            "category": "jewelry",
            "price": 12000.0,
            "description": "Classic diamond stud earrings, perfect for any occasion",
            "features": ["Natural diamonds", "18K Gold", "Timeless design"],
            "materials": ["Natural Diamonds", "18K White Gold"],
            "design_story": "A Tiffany classic since 1886",
            "inventory_status": "In Stock",
            "seasonal_collection": "Classic",
            "tags": ["diamonds", "classic", "elegant", "timeless"],
        },
    ]
