import logging
import re
from typing import Any, Dict, List

from models.schemas import ComplianceCheck
from utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ComplianceService:
    """Service for checking script compliance with brand guidelines and detecting PII"""

    def __init__(self):
        self.luxury_guidelines = set(settings.luxury_brand_guidelines)
        self.forbidden_words = set(settings.forbidden_words)

        # PII patterns
        self.pii_patterns = {
            "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
            "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
            "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
            "credit_card": r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b",
            "address": r"\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr)\b",
            "name": r"\b[A-Z][a-z]+\s+[A-Z][a-z]+\b",
        }

        # Luxury tone indicators
        self.luxury_indicators = {
            "sophisticated": [
                "craftsmanship",
                "heritage",
                "exclusivity",
                "refinement",
                "elegance",
                "prestige",
                "distinction",
                "sophistication",
                "luxury",
                "premium",
            ],
            "professional": [
                "expertise",
                "knowledge",
                "experience",
                "professional",
                "quality",
                "standard",
                "excellence",
                "reputation",
                "authority",
                "trust",
            ],
            "friendly": [
                "welcome",
                "delighted",
                "pleasure",
                "assist",
                "help",
                "guide",
                "recommend",
                "suggest",
                "personal",
                "tailored",
                "customized",
            ],
            "educational": [
                "learn",
                "discover",
                "explore",
                "understand",
                "appreciate",
                "history",
                "story",
                "background",
                "technique",
                "process",
            ],
            "exclusive": [
                "limited",
                "rare",
                "unique",
                "exclusive",
                "special",
                "distinctive",
                "signature",
                "iconic",
                "legendary",
                "timeless",
                "heritage",
            ],
        }

    async def check_script_compliance(self, script_content: str) -> ComplianceCheck:
        """Check a script for compliance with brand guidelines"""

        try:
            # Check for PII
            pii_detected = self._check_pii(script_content)

            # Check for forbidden words
            forbidden_words = self._check_forbidden_words(script_content)

            # Calculate tone compliance
            tone_compliance = self._calculate_tone_compliance(script_content)

            # Calculate brand guideline adherence
            brand_guideline_score = self._calculate_brand_guideline_score(script_content)

            # Calculate overall compliance
            overall_compliance = self._calculate_overall_compliance(
                pii_detected, forbidden_words, tone_compliance, brand_guideline_score
            )

            compliance_check = ComplianceCheck(
                script_id="",  # Will be set by caller
                pii_detected=pii_detected,
                forbidden_words=forbidden_words,
                tone_compliance=tone_compliance,
                brand_guideline_score=brand_guideline_score,
                overall_compliance=overall_compliance,
            )

            logger.info(f"Compliance check completed: {overall_compliance:.2f}")
            return compliance_check

        except Exception as e:
            logger.error(f"Compliance check failed: {e}")
            # Return a default compliance check with low scores
            return ComplianceCheck(
                script_id="",
                pii_detected=True,  # Assume worst case
                forbidden_words=["compliance_check_failed"],
                tone_compliance=0.0,
                brand_guideline_score=0.0,
                overall_compliance=0.0,
            )

    def _check_pii(self, text: str) -> bool:
        """Check if text contains PII patterns"""

        text_lower = text.lower()

        for pii_type, pattern in self.pii_patterns.items():
            if re.search(pattern, text_lower):
                logger.warning(f"PII detected in script: {pii_type}")
                return True

        return False

    def _check_forbidden_words(self, text: str) -> List[str]:
        """Check for forbidden words in the text"""

        text_lower = text.lower()
        found_words = []

        for word in self.forbidden_words:
            if word.lower() in text_lower:
                found_words.append(word)

        if found_words:
            logger.warning(f"Forbidden words found: {found_words}")

        return found_words

    def _calculate_tone_compliance(self, text: str) -> float:
        """Calculate how well the text matches luxury tone guidelines"""

        text_lower = text.lower()
        total_score = 0.0
        max_score = 0.0

        for tone, indicators in self.luxury_indicators.items():
            tone_score = 0.0
            for indicator in indicators:
                if indicator.lower() in text_lower:
                    tone_score += 1.0

            # Normalize tone score
            if indicators:
                tone_score = min(tone_score / len(indicators), 1.0)

            total_score += tone_score
            max_score += 1.0

        if max_score > 0:
            return total_score / max_score

        return 0.0

    def _calculate_brand_guideline_score(self, text: str) -> float:
        """Calculate adherence to luxury brand guidelines"""

        text_lower = text.lower()
        guideline_matches = 0

        for guideline in self.luxury_guidelines:
            if guideline.lower() in text_lower:
                guideline_matches += 1

        # Calculate percentage of guidelines met
        if self.luxury_guidelines:
            return guideline_matches / len(self.luxury_guidelines)

        return 0.0

    def _calculate_overall_compliance(
        self,
        pii_detected: bool,
        forbidden_words: List[str],
        tone_compliance: float,
        brand_guideline_score: float,
    ) -> float:
        """Calculate overall compliance score"""

        # Start with base score
        base_score = 0.0

        # PII detection heavily penalizes compliance
        if pii_detected:
            base_score -= 0.5

        # Forbidden words reduce compliance
        forbidden_penalty = len(forbidden_words) * 0.1
        base_score -= min(forbidden_penalty, 0.3)  # Cap penalty at 0.3

        # Add positive scores
        base_score += tone_compliance * 0.4
        base_score += brand_guideline_score * 0.3

        # Ensure score is between 0 and 1
        return max(0.0, min(1.0, base_score))

    async def get_compliance_report(self, script_content: str) -> Dict[str, Any]:
        """Generate a detailed compliance report"""

        compliance_check = await self.check_script_compliance(script_content)

        # Additional analysis
        word_count = len(script_content.split())
        sentence_count = len(re.split(r"[.!?]+", script_content))
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0

        # Tone distribution analysis
        tone_distribution = {}
        for tone, indicators in self.luxury_indicators.items():
            tone_count = sum(
                1 for indicator in indicators if indicator.lower() in script_content.lower()
            )
            tone_distribution[tone] = tone_count

        return {
            "compliance_check": compliance_check.dict(),
            "text_analysis": {
                "word_count": word_count,
                "sentence_count": sentence_count,
                "average_sentence_length": round(avg_sentence_length, 2),
            },
            "tone_distribution": tone_distribution,
            "recommendations": self._generate_recommendations(compliance_check),
        }

    def _generate_recommendations(self, compliance_check: ComplianceCheck) -> List[str]:
        """Generate improvement recommendations based on compliance check"""

        recommendations = []

        if compliance_check.pii_detected:
            recommendations.append("Remove any personal information from the script")

        if compliance_check.forbidden_words:
            recommendations.append(
                f"Replace forbidden words: {', '.join(compliance_check.forbidden_words)}"
            )

        if compliance_check.tone_compliance < 0.7:
            recommendations.append("Enhance luxury tone indicators and sophisticated language")

        if compliance_check.brand_guideline_score < 0.6:
            recommendations.append("Better align with luxury brand guidelines and values")

        if compliance_check.overall_compliance < 0.8:
            recommendations.append("Overall script needs refinement to meet luxury standards")

        if not recommendations:
            recommendations.append("Script meets all compliance requirements")

        return recommendations

    async def validate_script_before_generation(
        self,
        keywords: List[str],
        trends: List[str],
        product_info: Dict[str, Any],
        customer_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Validate input parameters before script generation"""

        validation_result = {"valid": True, "warnings": [], "errors": []}

        # Check keywords
        if not keywords:
            validation_result["errors"].append("Keywords are required")
            validation_result["valid"] = False

        # Check for potentially problematic keywords
        problematic_keywords = []
        for keyword in keywords:
            if keyword.lower() in self.forbidden_words:
                problematic_keywords.append(keyword)

        if problematic_keywords:
            validation_result["warnings"].append(
                f"Potentially problematic keywords: {', '.join(problematic_keywords)}"
            )

        # Validate customer data for PII
        if customer_data:
            customer_text = str(customer_data)
            if self._check_pii(customer_text):
                validation_result["warnings"].append("Customer data may contain PII")

        return validation_result
