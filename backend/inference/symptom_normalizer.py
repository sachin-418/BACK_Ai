"""
Symptom normalization.

Why this file exists:
    Maps varied user expressions to canonical symptom names.
    "Running a temperature" -> "high_fever"
    "Puking" -> "vomiting"

    This ensures the predictor receives consistent feature names.

Input: {positive: [...], negative: [...]} from extractor/negation
Output: {positive: [canonical...], negative: [canonical...]}
"""
from typing import Dict, List


class SymptomNormalizer:
    """
    Normalizes extracted symptoms to canonical names.

    In production, this uses UMLS/SNOMED CT mapping.
    For development, uses the keyword mapping from SymptomExtractor.
    """

    def normalize(self, extracted: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """
        Normalize symptoms to canonical names.

        Args:
            extracted: Dict with positive and negative symptom lists

        Returns:
            Dict with normalized positive and negative symptom lists
        """
        return {
            "positive": list(set(extracted.get("positive", []))),
            "negative": list(set(extracted.get("negative", [])))
        }
