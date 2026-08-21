from pydantic import BaseModel
from typing import List, Optional, Dict, Any
class PredictionResult(BaseModel):
    disease: str
    probability: float
    confidence: str
    supporting_symptoms: List[str] = []
    explanation: Optional[Dict[str, Any]] = None
class FollowUpQuestion(BaseModel):
    question_id: str
    text: str
    expected_information_gain: Optional[float] = None
