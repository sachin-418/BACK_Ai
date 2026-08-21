"""
Voice assessment API routes.

Why this file exists:
    Receives audio files, forwards to faster-whisper STT service,
    then runs the same assessment pipeline as text input.

Input: POST /voice with audio file
Output: Same as text assessment (transcript + predictions)
"""
from fastapi import APIRouter, UploadFile, File
from backend.services.speech_service import SpeechService
from backend.api.routes.assessment import create_assessment
from backend.schemas.assessment import SymptomInput

router = APIRouter()
speech = SpeechService()

@router.post("/voice")
async def voice_assessment(audio: UploadFile = File(...)):
    """Upload audio, transcribe, and assess."""
    # Step 1: Speech-to-text
    transcript = await speech.transcribe(audio)

    # Step 2: Return the transcript for user review before assessment.
    assessment = await create_assessment(SymptomInput(text=transcript))
    response = assessment.model_dump() if hasattr(assessment, "model_dump") else assessment.dict()
    response["transcript"] = transcript
    return response
