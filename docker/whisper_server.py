import os
import io
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse

app = FastAPI(title="Whisper STT Service")

_model = None

def get_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        model_size = os.getenv("WHISPER_MODEL_SIZE", "small")
        device = os.getenv("WHISPER_DEVICE", "cpu")
        compute_type = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
        _model = WhisperModel(model_size, device=device, compute_type=compute_type)
    return _model

@app.post("/v1/audio/transcriptions")
async def transcribe(audio: UploadFile = File(...)):
    model = get_model()
    audio_bytes = await audio.read()
    segments, info = model.transcribe(io.BytesIO(audio_bytes), beam_size=5)
    text = " ".join([segment.text for segment in segments])
    return JSONResponse(content={
        "text": text.strip(),
        "language": info.language,
        "duration": info.duration
    })

@app.get("/health")
async def health():
    return {"status": "healthy"}
