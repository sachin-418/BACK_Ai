"""
Emergency symptom detector.

Why this file exists:
    Screens for life-threatening symptoms BEFORE any disease prediction.
    Safety-critical: must run first on every assessment.

Input: Raw user text or extracted symptoms
Output: {is_emergency, emergency_type, severity, message}

What to explain in interview:
    - Why emergency detection runs before prediction (safety)
    - How keyword-based rules catch critical patterns
    - Why we never return a disease prediction for emergencies
"""
import re
from typing import Dict, List, Tuple


class EmergencyDetector:
    """
    Detects emergency medical symptoms using rule-based keyword matching.

    This is intentionally simple and rule-based (not ML) because:
    1. Emergency detection must be 100% deterministic
    2. False negatives are dangerous; false positives are acceptable
    3. Rules are auditable and explainable
    """

    PATTERNS: List[Tuple[str, str, List[str]]] = [
        ("cardiac", "critical", [
            "chest pressure", "chest pain", "crushing chest", "pain radiating to arm",
            "pain radiating to jaw", "severe chest", "heart attack", "cardiac arrest"
        ]),
        ("stroke", "critical", [
            "sudden weakness", "one-sided weakness", "facial droop", "slurred speech",
            "sudden confusion", "sudden vision loss", "worst headache", "thunderclap headache",
            "cannot move one side", "drooping face"
        ]),
        ("respiratory", "critical", [
            "cannot breathe", "severe breathing difficulty", "gasping", "blue lips",
            "blue fingernails", "severe asthma attack", "choking", "struggling to breathe",
            "not getting air", "respiratory distress"
        ]),
        ("hemorrhage", "critical", [
            "vomiting blood", "coughing blood", "severe uncontrolled bleeding",
            "blood in stool", "black tarry stool", "coughing up blood", "hemoptysis",
            "hematemesis", "rectal bleeding", "heavy bleeding"
        ]),
        ("neurological", "critical", [
            "loss of consciousness", "passed out", "unconscious", "seizure",
            "convulsions", "stiff neck with fever", "severe sudden headache",
            "worst headache of my life", "head trauma with confusion"
        ]),
        ("anaphylaxis", "critical", [
            "throat closing", "difficulty swallowing", "swelling of face",
            "swelling of tongue", "severe allergic reaction", "anaphylaxis",
            "cannot swallow", "tight throat"
        ]),
        ("trauma", "critical", [
            "severe injury", "major accident", "penetrating wound",
            "head injury with confusion", "fall and cannot move", "amputation"
        ]),
    ]

    def __init__(self):
        pass

    def detect(self, text: str) -> Dict:
        """Detect emergency symptoms in user text."""
        text_lower = text.lower()

        for category, severity, keywords in self.PATTERNS:
            for keyword in keywords:
                if keyword in text_lower:
                    return {
                        "is_emergency": True,
                        "emergency_type": category,
                        "severity": severity,
                        "message": self._get_emergency_message(category),
                        "matched_keyword": keyword
                    }

        return {
            "is_emergency": False,
            "emergency_type": None,
            "severity": None,
            "message": None,
            "matched_keyword": None
        }

    def _get_emergency_message(self, category: str) -> str:
        messages = {
            "cardiac": (
                "Potential emergency warning detected: symptoms suggestive of a cardiac event. "
                "Please seek immediate medical attention. Call your local emergency number (911/112) "
                "or go to the nearest emergency room."
            ),
            "stroke": (
                "Potential emergency warning detected: symptoms suggestive of stroke. "
                "Time is critical. Call emergency services immediately. Do not drive yourself."
            ),
            "respiratory": (
                "Potential emergency warning detected: severe breathing difficulty. "
                "This requires immediate medical attention. Call emergency services now."
            ),
            "hemorrhage": (
                "Potential emergency warning detected: severe bleeding. "
                "Seek immediate medical attention. Call emergency services."
            ),
            "neurological": (
                "Potential emergency warning detected: serious neurological symptoms. "
                "Seek immediate medical evaluation. Call emergency services."
            ),
            "anaphylaxis": (
                "Potential emergency warning detected: severe allergic reaction. "
                "If you have an epinephrine auto-injector, use it now and call emergency services."
            ),
            "trauma": (
                "Potential emergency warning detected: serious injury. "
                "Seek immediate medical attention. Do not move if spinal injury is suspected."
            ),
        }
        return messages.get(category, "Potential emergency detected. Please seek immediate medical attention.")
