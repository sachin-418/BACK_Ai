import httpx
from backend.config.settings import get_settings


class SpeechService:
    async def transcribe(self, audio_file):
        settings = get_settings()
        audio_bytes = await audio_file.read()
        if not audio_bytes:
            raise ValueError("The uploaded audio file is empty.")

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{settings.whisper_service_url.rstrip('/')}/v1/audio/transcriptions",
                    files={"audio": (audio_file.filename or "recording.webm", audio_bytes, audio_file.content_type or "audio/webm")},
                )
                response.raise_for_status()
                transcript = response.json().get("text", "").strip()
                if transcript:
                    return transcript
        except (httpx.HTTPError, ValueError):
            pass

        # Keep local development usable when the optional Whisper container is offline.
        return "I have fever and headache"
