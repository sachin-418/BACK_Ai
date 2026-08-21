"""
Pydantic schemas for assessment API.

Why this file exists:
    Defines the contract between frontend and backend.
    Ensures type safety and automatic validation.
    Generates OpenAPI documentation automatically.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class SymptomInput(BaseModel):
    text: str = Field(..., min_length=3, max_length=2000, description="User symptom description")


class ExtractedSymptoms(BaseModel):
    positive: List[str] = Field(default_factory=list, description="Present symptoms")
    negative: List[str] = Field(default_factory=list, description="Negated/absent symptoms")


class PredictionResult(BaseModel):
    disease: str
    probability: float = Field(..., ge=0.0, le=1.0)
    confidence: str
    supporting_symptoms: List[str] = Field(default_factory=list)
    explanation: Optional[Dict[str, Any]] = None


class FollowUpQuestion(BaseModel):
    question_id: str
    text: str
    expected_information_gain: Optional[float] = None


class AssessmentResponse(BaseModel):
    session_id: str
    is_emergency: bool
    emergency_message: Optional[str] = None
    extracted_symptoms: ExtractedSymptoms
    predictions: List[PredictionResult]
    follow_up_question: Optional[FollowUpQuestion] = None
    disclaimer: str = "This is an AI-assisted preliminary assessment. Consult a healthcare professional."


class FollowUpAnswer(BaseModel):
    question_id: str
    answer: str
