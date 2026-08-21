"""
Confidence scoring and calibration.

Why this file exists:
    Converts raw model scores into user-friendly confidence categories.
    Ensures users understand prediction reliability.

Input: Probability score (0.0 - 1.0)
Output: Confidence category string
"""


class ConfidenceScorer:
    """
    Converts model probabilities to confidence categories.

    Categories:
    - Very Low (0.00-0.20): Unreliable, flag as insufficient
    - Low (0.20-0.40): Suggest more symptoms
    - Moderate (0.40-0.60): Standard assessment
    - High (0.60-0.80): Reliable prediction
    - Very High (0.80-1.00): Strong suggestion
    """

    def categorize(self, probability: float) -> str:
        """Categorize a probability score."""
        if probability < 0.20:
            return "very_low"
        elif probability < 0.40:
            return "low"
        elif probability < 0.60:
            return "moderate"
        elif probability < 0.80:
            return "high"
        else:
            return "very_high"

    def get_description(self, category: str) -> str:
        """Get human-readable description for a category."""
        descriptions = {
            "very_low": "Very Low Confidence - Assessment is unreliable. Please provide more symptoms.",
            "low": "Low Confidence - More information needed for reliable assessment.",
            "moderate": "Moderate Confidence - Standard preliminary assessment.",
            "high": "High Confidence - Reliable prediction based on provided symptoms.",
            "very_high": "Very High Confidence - Strong suggestion, but still requires professional confirmation.",
        }
        return descriptions.get(category, "Unknown confidence level")
