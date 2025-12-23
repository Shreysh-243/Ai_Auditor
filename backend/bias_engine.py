from typing import Dict
from .bias_config import BIAS_CATEGORIES  # <-- changed to relative import

class BiasEngine:
    def __init__(self):
        self.categories = BIAS_CATEGORIES

    def detect_bias(self, text: str) -> Dict:
        """
        Detect biased language in text
        """
        text_lower = text.lower()
        detected_biases = []

        for category, patterns in self.categories.items():
            for pattern in patterns:
                if pattern in text_lower:
                    detected_biases.append({
                        "category": category,
                        "pattern": pattern
                    })

        return {
            "bias_detected": len(detected_biases) > 0,
            "bias_count": len(detected_biases),
            "bias_details": detected_biases
        }
