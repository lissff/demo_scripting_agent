import json
import logging
import uuid
from typing import Any, Dict, List

import httpx
from models.schemas import ScriptOption, ScriptTone
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class OllamaService:
    """Service for interacting with Ollama LLM runtime"""

    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.timeout = settings.ollama_timeout
        self.client = httpx.AsyncClient(timeout=self.timeout)

        # Import segmentation service
        try:
            from services.segmentation_service import SegmentationService

            self.segmentation_service = SegmentationService()
        except ImportError:
            logger.warning("Segmentation service not available, using basic prompts")
            self.segmentation_service = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    async def health_check(self) -> bool:
        """Check if Ollama service is healthy"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False

    def get_available_models(self) -> List[str]:
        """Get available Ollama models for intelligent model selection"""
        try:
            # Use synchronous client for this method
            with httpx.Client(timeout=10.0) as sync_client:
                response = sync_client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    models_data = response.json()
                    return [model["name"] for model in models_data.get("models", [])]
                return [self.model]  # Fallback to default model
        except Exception as e:
            logger.warning(f"Failed to get Ollama models: {e}")
            return [self.model]  # Fallback to default model

    async def generate_script(
        self,
        keywords: List[str],
        trends: List[str],
        product_info: Dict[str, Any],
        customer_data: Dict[str, Any],
        tone: ScriptTone,
        length: int = 500,
        use_segmentation: bool = True,
    ) -> str:
        """Generate a sales script using Ollama with optional segmentation"""

        if use_segmentation and self.segmentation_service and customer_data:
            # Use segmentation-based prompt
            prompt = await self._build_segmentation_prompt(
                keywords, trends, product_info, customer_data, tone, length
            )
        else:
            # Use basic prompt
            prompt = self._build_script_prompt(
                keywords, trends, product_info, customer_data, tone, length
            )

        try:
            # Call Ollama API
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": settings.temperature,
                        "num_predict": settings.max_tokens,
                        "top_k": 40,
                        "top_p": 0.9,
                        "repeat_penalty": 1.1,
                    },
                },
            )

            if response.status_code == 200:
                result = response.json()
                script = result.get("response", "").strip()

                # Post-process the script
                script = self._post_process_script(script, tone)

                logger.info(f"Generated script with Ollama, length: {len(script)}")
                return script
            else:
                logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                raise Exception(f"Ollama API error: {response.status_code}")

        except Exception as e:
            logger.error(f"Script generation failed: {e}")
            raise Exception(f"Script generation failed: {str(e)}")

    async def generate_multiple_scripts(
        self,
        keywords: List[str],
        trends: List[str],
        product_info: Dict[str, Any],
        customer_data: Dict[str, Any],
        tone: ScriptTone,
        length: int = 500,
        variations: int = 3,
        use_segmentation: bool = True,
    ) -> List[ScriptOption]:
        """Generate multiple script variations with segmentation support"""

        scripts = []

        for i in range(variations):
            try:
                # Add variation to keywords for diversity
                variation_keywords = keywords + [f"variation_{i+1}"]

                content = await self.generate_script(
                    variation_keywords,
                    trends,
                    product_info,
                    customer_data,
                    tone,
                    length,
                    use_segmentation,
                )

                script_option = ScriptOption(
                    id=str(uuid.uuid4()),
                    content=content,
                    tone=tone,
                    length=len(content),
                    relevance_score=0.8,  # Will be calculated by similarity search
                    compliance_score=0.9,  # Will be calculated by compliance check
                    metadata={
                        "variation": i + 1,
                        "keywords": keywords,
                        "trends": trends,
                        "product_info": product_info,
                        "customer_data": customer_data,
                        "segmentation_used": use_segmentation
                        and self.segmentation_service is not None,
                    },
                )

                scripts.append(script_option)

            except Exception as e:
                logger.error(f"Failed to generate variation {i+1}: {e}")
                continue

        return scripts

    async def _build_segmentation_prompt(
        self,
        keywords: List[str],
        trends: List[str],
        product_info: Dict[str, Any],
        customer_data: Dict[str, Any],
        tone: ScriptTone,
        length: int,
    ) -> str:
        """Build segmentation-based prompt for script generation"""

        try:
            # Analyze customer behavior to determine segment
            purchase_history = customer_data.get("purchase_history", [])
            customer_profile = self.segmentation_service.analyze_customer_behavior(
                customer_data, purchase_history
            )

            # Get segmentation strategy
            strategy_config = self.segmentation_service.get_segmentation_strategy(
                customer_profile.segment, customer_profile.tier
            )

            # Generate segmentation-specific prompt
            prompt = self.segmentation_service.generate_segmentation_prompt(
                strategy_config, customer_profile, product_info
            )

            # Add keywords and trends
            prompt += f"""

KEYWORDS: {', '.join(keywords)}
TRENDS: {', '.join(trends) if trends else 'Current luxury market trends'}

REQUIREMENTS:
- Tone: {tone.value}
- Length: Approximately {length} characters
- Style: Sophisticated, refined, never desperate or pushy
- Focus: Highlight craftsmanship, heritage, and exclusivity
- Language: Polished and professional

Generate a compelling sales script that:"""

            # Add strategy-specific requirements
            if strategy_config.primary_strategies:
                primary_strategy = strategy_config.primary_strategies[0]
                prompt += self.segmentation_service._get_strategy_specific_requirements(
                    primary_strategy
                )

            prompt += """

SCRIPT:"""

            logger.info(
                f"Generated segmentation-based prompt for {customer_profile.segment.value} customer"
            )
            return prompt

        except Exception as e:
            logger.error(f"Failed to build segmentation prompt: {e}, falling back to basic prompt")
            return self._build_script_prompt(
                keywords, trends, product_info, customer_data, tone, length
            )

    def _build_script_prompt(
        self,
        keywords: List[str],
        trends: List[str],
        product_info: Dict[str, Any],
        customer_data: Dict[str, Any],
        tone: ScriptTone,
        length: int,
    ) -> str:
        """Build the basic prompt for script generation"""

        prompt = f"""You are an expert luxury retail sales associate. Generate a {tone.value} sales script based on the following information:

KEYWORDS: {', '.join(keywords)}
TRENDS: {', '.join(trends) if trends else 'Current luxury market trends'}

PRODUCT INFORMATION:
{self._format_product_info(product_info)}

CUSTOMER DATA:
{self._format_customer_data(customer_data)}

REQUIREMENTS:
- Tone: {tone.value}
- Length: Approximately {length} characters
- Style: Sophisticated, refined, never desperate or pushy
- Focus: Highlight craftsmanship, heritage, and exclusivity
- Language: Polished and professional

Generate a compelling sales script that:
1. Opens with an engaging introduction
2. Connects the product to customer interests
3. Highlights key features and benefits
4. Creates emotional connection
5. Ends with a gentle invitation to explore further

SCRIPT:"""

        return prompt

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

    def _format_customer_data(self, customer_data: Dict[str, Any]) -> str:
        """Format customer data for the prompt (ensuring no PII)"""
        if not customer_data:
            return "Customer details not specified"

        # Filter out potentially sensitive information
        safe_keys = [
            "segment",
            "tier",
            "preferences",
            "budget_range",
            "style_preferences",
            "preferred_brands",
        ]
        formatted = []

        for key in safe_keys:
            if key in customer_data:
                value = customer_data[key]
                if isinstance(value, list):
                    formatted.append(f"- {key}: {', '.join(map(str, value))}")
                else:
                    formatted.append(f"- {key}: {value}")

        return "\n".join(formatted) if formatted else "Customer preferences available"

    def _post_process_script(self, script: str, tone: ScriptTone) -> str:
        """Post-process the generated script"""

        # Remove any markdown formatting
        script = script.replace("**", "").replace("*", "").replace("#", "")

        # Ensure proper sentence structure
        script = script.strip()
        if not script.endswith((".", "!", "?")):
            script += "."

        # Remove any excessive whitespace
        script = " ".join(script.split())

        return script

    async def analyze_tone(self, text: str) -> Dict[str, float]:
        """Analyze the tone of a given text"""
        try:
            prompt = f"""Analyze the tone of the following sales script and provide scores (0-1) for each tone category:

TEXT: {text}

Provide scores for:
- sophisticated
- professional  
- friendly
- educational
- exclusive

Respond in JSON format only:"""

            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.1, "num_predict": 200},
                },
            )

            if response.status_code == 200:
                result = response.json()
                response_text = result.get("response", "")

                # Try to parse JSON response
                try:
                    tone_scores = json.loads(response_text)
                    return tone_scores
                except json.JSONDecodeError:
                    logger.warning("Failed to parse tone analysis response")
                    return {}
            else:
                logger.error(f"Tone analysis failed: {response.status_code}")
                return {}

        except Exception as e:
            logger.error(f"Tone analysis error: {e}")
            return {}

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
