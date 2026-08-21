"""
Test emergency detection.

Why these tests matter:
    Emergency detection is the most critical safety component.
    False negatives (missing an emergency) could be life-threatening.
    These tests ensure the system correctly identifies emergencies.
"""
import pytest
from backend.inference.emergency_detector import EmergencyDetector


detector = EmergencyDetector()


def test_chest_pain_emergency():
    """Chest pain should trigger cardiac emergency."""
    result = detector.detect("I have severe chest pain radiating to my arm")
    assert result["is_emergency"] is True
    assert result["emergency_type"] == "cardiac"


def test_stroke_emergency():
    """Stroke symptoms should trigger emergency."""
    result = detector.detect("Sudden weakness on one side and slurred speech")
    assert result["is_emergency"] is True
    assert result["emergency_type"] == "stroke"


def test_no_emergency():
    """Non-emergency symptoms should not trigger."""
    result = detector.detect("I have a mild headache and runny nose")
    assert result["is_emergency"] is False


def test_breathing_emergency():
    """Severe breathing difficulty should trigger respiratory emergency."""
    result = detector.detect("I cannot breathe and my lips are turning blue")
    assert result["is_emergency"] is True
    assert result["emergency_type"] == "respiratory"


def test_bleeding_emergency():
    """Severe bleeding should trigger hemorrhage emergency."""
    result = detector.detect("I am vomiting blood and feel very weak")
    assert result["is_emergency"] is True
    assert result["emergency_type"] == "hemorrhage"
