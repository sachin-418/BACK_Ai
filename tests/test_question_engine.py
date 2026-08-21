# test_question_engine.py
import pytest
from backend.inference.question_engine import QuestionEngine


def test_get_next_question_is_deterministic_without_predictions():
    """When no model prediction exists, the next question should be stable and reproducible."""
    engine = QuestionEngine()
    q1 = engine.get_next_question({"positive": [], "negative": []}, [])
    q2 = engine.get_next_question({"positive": [], "negative": []}, [])

    assert q1 is not None
    assert q2 is not None
    assert q1["question_id"] == q2["question_id"]


def test_get_next_question_prefers_medically_relevant_followup():
    """When a top disease is known, the engine should ask the most relevant disease question next."""
    engine = QuestionEngine()
    question = engine.get_next_question({"positive": ["cough"], "negative": []}, [{"disease": "Pneumonia"}])

    assert question is not None
    assert question["question_id"] == "pneumonia_q1"
