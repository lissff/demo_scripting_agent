import logging
from datetime import datetime

import uvicorn
from api.customers import router as customer_router
from api.feedback import router as feedback_router
from api.products import router as product_router
from api.script_generation import router as script_router
from api.advanced_script_generation import router as advanced_script_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Luxury Sales Script Agent - Level 2",
    description="Production-ready AI sales assistant for luxury retail",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],  # Streamlit frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(script_router, prefix="/api/v1/scripts", tags=["Script Generation"])
app.include_router(advanced_script_router, prefix="/api/v1/advanced-scripts", tags=["Advanced AI Script Generation"])
app.include_router(feedback_router, prefix="/api/v1/feedback", tags=["Feedback"])
app.include_router(product_router, prefix="/api/v1/products", tags=["Products"])
app.include_router(customer_router, prefix="/api/v1/customers", tags=["Customers"])


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "2.0.0",
        "services": {"ollama": "connected", "qdrant": "connected"},
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Luxury Sales Script Agent - Level 2",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, log_level="info")
