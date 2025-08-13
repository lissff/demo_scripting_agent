import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the Luxury Sales AI Agent"""
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', '0.7'))
    OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', '2000'))
    
    # File Paths
    PROFILES_DIR = 'profiles'
    PROMPTS_DIR = 'prompts'
    TEMPLATES_DIR = 'templates'
    
    # Sales Script Configuration
    MAX_SCRIPT_LENGTH = int(os.getenv('MAX_SCRIPT_LENGTH', '500'))
    SCRIPT_STYLE = os.getenv('SCRIPT_STYLE', 'professional')
    
    # Customer Profile Settings
    DEFAULT_PROFILE_FIELDS = [
        'name', 'age', 'gender', 'budget_range', 'style_preferences',
        'occasion', 'previous_purchases', 'communication_style'
    ]
    
    # Luxury Brand Settings
    SUPPORTED_BRANDS = [
        'Louis Vuitton', 'Chanel', 'Hermès', 'Gucci', 'Prada',
        'Cartier', 'Rolex', 'Tiffany & Co.', 'Bottega Veneta'
    ]
    
    # Product Categories
    PRODUCT_CATEGORIES = [
        'handbags', 'shoes', 'jewelry', 'watches', 'clothing',
        'accessories', 'perfumes', 'home_decor'
    ]
    
    @classmethod
    def validate_config(cls):
        """Validate that all required configuration is present"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OpenAI API key is required. Please set OPENAI_API_KEY environment variable.")
        
        return True
