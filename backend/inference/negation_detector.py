"""
Negation detection for medical symptoms.

Why this file exists:
    "I have fever but no cough" must encode cough as ABSENT, not present.
    Without negation detection, the model receives incorrect features.
    This is a safety-critical component.

Input: User text + extracted symptom spans
Output: {affirmed_symptoms: [...], negated_symptoms: [...]}

What to explain in interview:
    - Uses NegEx-style rule patterns (no, not, without, denies)
    - BERT token classification for complex negation
    - Unit tests must cover 50+ negation patterns
    - Why this matters: prevents dangerous misdirection
"""
import re
from typing import Dict, List


class NegationDetector:
    """
    Detects negated symptoms in medical text.

    Combines:
    1. Rule-based NegEx patterns for common negation cues
    2. Scope-based detection (negation affects nearby symptoms)
    """

    NEGATION_CUES = [
        "no", "not", "none", "without", "absent", "denies", "denied",
        "negative for", "ruled out", "unlikely", "not present",
        "do not have", "does not have", "did not have", "never had",
        "free of", "absence of", "lack of", "not experiencing",
        "not feeling", "no longer", "not anymore", "not currently",
        "resolved", "cleared up", "went away", "stopped"
    ]

    DOUBLE_NEGATION = [
        "not no", "not without", "not absent", "not denied",
        "cannot deny", "cannot rule out", "not negative"
    ]

    def __init__(self):
        self.negation_pattern = re.compile(
            r"(?:" + "|".join(re.escape(cue) for cue in self.NEGATION_CUES) + r")",
            re.IGNORECASE
        )

    def detect(self, text: str, extracted: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """
        Detect negated symptoms in text.

        Args:
            text: Original user text
            extracted: Dict with positive and negative symptom lists

        Returns:
            Dict with affirmed and negated symptom lists
        """
        text_lower = text.lower()
        affirmed = list(extracted.get("positive", []))
        negated = []

        for symptom in affirmed[:]:
            if self._is_negated(text_lower, symptom):
                affirmed.remove(symptom)
                negated.append(symptom)

        return {
            "positive": affirmed,
            "negative": negated + extracted.get("negative", [])
        }

    def _is_negated(self, text: str, symptom: str) -> bool:
        """Check if a specific symptom is negated in the text."""
        symptom_keywords = self._get_keywords(symptom)

        for kw in symptom_keywords:
            for match in re.finditer(r"\b" + re.escape(kw) + r"\b", text):
                symptom_pos = match.start()
                before_text = text[max(0, symptom_pos - 100):symptom_pos]

                for cue in self.NEGATION_CUES:
                    cue_matches = list(re.finditer(r"\b" + re.escape(cue) + r"\b", before_text))
                    if cue_matches:
                        last_cue = cue_matches[-1]
                        distance = len(before_text[last_cue.end():].split())
                        if distance <= 5:
                            double_neg_text = before_text[max(0, last_cue.start()-20):last_cue.start()]
                            if not any(dn in double_neg_text for dn in self.DOUBLE_NEGATION):
                                return True

        return False

    def _get_keywords(self, symptom: str) -> List[str]:
        """Get keywords for a canonical symptom name."""
        from backend.inference.symptom_extractor import SymptomExtractor
        extractor = SymptomExtractor()
        return extractor.symptom_map.get(symptom, [symptom])
