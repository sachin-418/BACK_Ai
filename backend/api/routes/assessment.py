from fastapi import APIRouter
from typing import Dict, Any
from uuid import uuid4
from backend.schemas.assessment import (
    SymptomInput, AssessmentResponse, FollowUpAnswer,
    ExtractedSymptoms, PredictionResult, FollowUpQuestion
)
from backend.inference.emergency_detector import EmergencyDetector
from backend.inference.symptom_extractor import SymptomExtractor
from backend.inference.negation_detector import NegationDetector
from backend.inference.symptom_normalizer import SymptomNormalizer
from backend.inference.predictor import Predictor
from backend.inference.question_engine import QuestionEngine
from backend.inference.confidence import ConfidenceScorer

router = APIRouter()

_emergency = None
_extractor = None
_negation = None
_normalizer = None
_predictor = None
_question = None
_confidence = None
_sessions: Dict[str, Dict[str, Any]] = {}
MIN_INTERVIEW_QUESTIONS = 5

def get_components():
    global _emergency, _extractor, _negation, _normalizer, _predictor, _question, _confidence
    if _emergency is None:
        _emergency = EmergencyDetector()
        _extractor = SymptomExtractor()
        _negation = NegationDetector()
        _normalizer = SymptomNormalizer()
        _predictor = Predictor()
        _question = QuestionEngine()
        _confidence = ConfidenceScorer()
    return _emergency, _extractor, _negation, _normalizer, _predictor, _question, _confidence


def _prediction_response(predictions_raw, confidence):
    predictions = []
    for pred in predictions_raw[:3]:
        predictions.append(PredictionResult(
            disease=pred["disease"],
            probability=pred["probability"],
            confidence=confidence.categorize(pred["probability"]),
            supporting_symptoms=pred.get("supporting", []),
            explanation=pred.get("explanation"),
        ))
    return predictions


def _question_response(question, symptoms, predictions_raw):
    if not question:
        return None
    return FollowUpQuestion(
        question_id=question["question_id"],
        text=question["text"],
        expected_information_gain=question.get("expected_information_gain"),
    )


def _is_complete(session: Dict[str, Any], next_question) -> bool:
    return next_question is None or len(session["answered_question_ids"]) >= MIN_INTERVIEW_QUESTIONS


@router.post("/assessment", response_model=AssessmentResponse)
async def create_assessment(payload: SymptomInput):
    emergency, extractor, negation, normalizer, predictor, question, confidence = get_components()
    
    emergency_result = emergency.detect(payload.text)
    if emergency_result["is_emergency"]:
        return AssessmentResponse(
            session_id="demo-session",
            is_emergency=True,
            emergency_message=emergency_result["message"],
            extracted_symptoms=ExtractedSymptoms(positive=[], negative=[]),
            predictions=[],
            follow_up_question=None,
        )
    
    extracted = extractor.extract(payload.text)
    negated = negation.detect(payload.text, extracted)
    normalized = normalizer.normalize(negated)
    predictions_raw = predictor.predict(normalized)
    
    session_id = str(uuid4())
    asked_question_ids = set()
    next_q_raw = question.get_next_question(normalized, predictions_raw, asked_question_ids)
    if next_q_raw:
        asked_question_ids.add(next_q_raw["question_id"])
    _sessions[session_id] = {
        "text": payload.text,
        "symptoms": normalized,
        "predictions": predictions_raw,
        "asked_question_ids": asked_question_ids,
        "answered_question_ids": set(),
    }
    
    return AssessmentResponse(
        session_id=session_id,
        is_emergency=False,
        emergency_message=None,
        extracted_symptoms=ExtractedSymptoms(
            positive=normalized.get("positive", []),
            negative=normalized.get("negative", [])
        ),
        # Keep diagnoses private until the interview has enough answers.
        predictions=[],
        follow_up_question=_question_response(next_q_raw, normalized, predictions_raw),
    )


@router.post("/assessment/{session_id}/followup")
async def follow_up(session_id: str, answer: FollowUpAnswer):
    """Record an answer, update the assessment, and return the next question."""
    session = _sessions.get(session_id)
    if session is None:
        return {"status": "error", "message": "Assessment session was not found."}

    emergency, extractor, negation, normalizer, predictor, question, confidence = get_components()
    text = (answer.answer or "").strip().lower()
    is_positive = any(token in text for token in [
        "yes", "y", "true", "sure", "confirm", "present", "have", "do", "feeling", "symptoms"
    ])
    is_negative = any(token in text for token in [
        "no", "not", "never", "none", "absent", "without", "deny", "denies"
    ])

    asked_question_ids = session["asked_question_ids"]
    asked_question_ids.add(answer.question_id)
    session["answered_question_ids"].add(answer.question_id)
    current_question = next(
        (item for questions in question.DISEASE_QUESTIONS.values() for item in questions if item["id"] == answer.question_id),
        None,
    )
    if current_question and current_question.get("symptom"):
        target = "positive" if is_positive and not is_negative else "negative" if is_negative else None
        if target and current_question["symptom"] not in session["symptoms"][target]:
            session["symptoms"][target].append(current_question["symptom"])

    predictions_raw = predictor.predict(session["symptoms"])
    session["predictions"] = predictions_raw
    next_q_raw = question.get_next_question(session["symptoms"], predictions_raw, asked_question_ids)
    if next_q_raw:
        asked_question_ids.add(next_q_raw["question_id"])

    complete = _is_complete(session, next_q_raw)
    response = {
        "status": "ok",
        "session_id": session_id,
        "question_id": answer.question_id,
        "answer": answer.answer,
        "message": "Follow-up answer recorded.",
        "next_question": None if complete else next_q_raw,
        "extracted_symptoms": session["symptoms"],
        "predictions": [item.model_dump() if hasattr(item, "model_dump") else item.dict() for item in _prediction_response(predictions_raw, confidence)] if complete else [],
        "assessment_complete": complete,
        "questions_answered": len(session["answered_question_ids"]),
        "questions_required": MIN_INTERVIEW_QUESTIONS,
        "disclaimer": "This is an AI-assisted preliminary assessment. Consult a healthcare professional.",
    }

    if is_positive and not is_negative:
        response["message"] = "Follow-up answer recorded as positive."
    elif is_negative and not is_positive:
        response["message"] = "Follow-up answer recorded as negative."

    return response