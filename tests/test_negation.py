"""
Test negation detection.

Why these tests matter:
    "I have fever but no cough" must encode cough as ABSENT.
    Without proper negation, the model receives wrong features.
    This is a safety-critical correctness test.
"""
import pytest
from backend.inference.symptom_extractor import SymptomExtractor
from backend.inference.negation_detector import NegationDetector


extractor = SymptomExtractor()
negation = NegationDetector()


def test_simple_negation():
    """"No cough" should result in cough being negative."""
    text = "I have fever and headache but no cough"
    extracted = extractor.extract(text)
    result = negation.detect(text, extracted)

    assert "fever" in result["positive"] or "high_fever" in result["positive"]
    assert "headache" in result["positive"]
    assert "cough" in result["negative"]
    assert "cough" not in result["positive"]


def test_without_negation():
    """"Without fever" should result in fever being negative."""
    text = "I have headache without fever"
    extracted = extractor.extract(text)
    result = negation.detect(text, extracted)

    assert "headache" in result["positive"]
    assert "high_fever" in result["negative"] or "fever" in result["negative"]


def test_denies_negation():
    """"Denies cough" should result in cough being negative."""
    text = "Patient denies cough, reports fever and headache"
    extracted = extractor.extract(text)
    result = negation.detect(text, extracted)

    assert "cough" in result["negative"]
    assert "cough" not in result["positive"]


def test_no_negation():
    """Positive symptoms without negation should remain positive."""
    text = "I have fever, headache, and cough"
    extracted = extractor.extract(text)
    result = negation.detect(text, extracted)

    assert "high_fever" in result["positive"] or "fever" in result["positive"]
    assert "headache" in result["positive"]
    assert "cough" in result["positive"]
    assert "cough" not in result["negative"]
