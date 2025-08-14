from functools import lru_cache
from typing import List, Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """Application settings and configuration"""

    # Application
    app_name: str = "Luxury Sales Script Agent - Level 2"
    app_version: str = "2.0.0"
    debug: bool = Field(default=False, env="DEBUG")

    # Server
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")

    # Ollama Configuration
    ollama_base_url: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="llama3:latest", env="OLLAMA_MODEL")
    ollama_timeout: int = Field(default=120, env="OLLAMA_TIMEOUT")

    # Qdrant Configuration
    qdrant_host: str = Field(default="localhost", env="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, env="QDRANT_PORT")
    qdrant_collection_name: str = Field(default="luxury_sales_scripts", env="QDRANT_COLLECTION")

    # OpenAI Configuration (fallback)
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")

    # Vector Database
    embedding_model: str = Field(default="all-MiniLM-L6-v2", env="EMBEDDING_MODEL")
    vector_dimension: int = Field(default=384, env="VECTOR_DIMENSION")

    # Security
    secret_key: str = Field(default="your-secret-key-here", env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # Compliance & Brand
    luxury_brand_guidelines: List[str] = Field(
        default=["polished", "refined", "sophisticated", "exclusive", "premium"]
    )
    forbidden_words: List[str] = Field(
        default=[
            "desperate",
            "urgent",
            "limited time",
            "act now",
            "don't miss out",
            "cheap",
            "discount",
            "sale",
            "clearance",
            "bargain",
        ]
    )

    # Script Generation
    max_script_length: int = Field(default=500, env="MAX_SCRIPT_LENGTH")
    script_variations: int = Field(default=3, env="SCRIPT_VARIATIONS")
    temperature: float = Field(default=0.7, env="TEMPERATURE")
    max_tokens: int = Field(default=2000, env="MAX_TOKENS")

    # Feedback & Learning
    feedback_retention_days: int = Field(default=365, env="FEEDBACK_RETENTION_DAYS")
    learning_rate: float = Field(default=0.1, env="LEARNING_RATE")

    # External APIs
    product_api_url: Optional[str] = Field(default=None, env="PRODUCT_API_URL")
    crm_api_url: Optional[str] = Field(default=None, env="CRM_API_URL")
    product_api_key: Optional[str] = Field(default=None, env="PRODUCT_API_KEY")
    crm_api_key: Optional[str] = Field(default=None, env="CRM_API_KEY")

    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: Optional[str] = Field(default=None, env="LOG_FILE")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Export settings instance
settings = get_settings()
