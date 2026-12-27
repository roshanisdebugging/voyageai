"""Text to speech: /api/tts/*.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, Depends
from typing import Callable, Optional
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel

from models import AuthUser
from deps import tts_limiter


# ── SARVAM AI TTS SYNTHESIS ENDPOINT ──

class TTSRequest(BaseModel):
    text: str
    target_language_code: Optional[str] = "hi-IN"
    speaker: Optional[str] = "meera"
    poi_id: Optional[str] = None


class SpeakRequest(BaseModel):
    text: Optional[str] = None
    language: Optional[str] = "hi-IN"
    speaker: Optional[str] = "ritu"
    place_id: Optional[str] = None
    place_name: Optional[str] = None
    category: Optional[str] = "attraction"
    address: Optional[str] = None


def build_tts_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/tts/synthesize", dependencies=[Depends(tts_limiter)])
    async def tts_synthesize(req: TTSRequest):
        try:
            from tts_service import synthesize_speech_sarvam
            base64_audio = await run_in_threadpool(
                synthesize_speech_sarvam,
                text=req.text,
                target_language_code=req.target_language_code or "hi-IN",
                speaker=req.speaker or "meera",
                poi_id=req.poi_id,
                max_chars=2000,   # tour-guide narration
            )
            return {
                "audio_base64": base64_audio,
                "format": "audio/wav",
                "speaker": req.speaker,
                "language": req.target_language_code,
                "status": "ok" if base64_audio else "unavailable"
            }
        except Exception as e:
            print(f"[TTS SYNTHESIZE ERROR]: {e}", flush=True)
            return {"audio_base64": None, "status": "error", "message": str(e)}

    @router.post("/api/tts/speak", dependencies=[Depends(tts_limiter)])
    def text_to_speech_endpoint(req: SpeakRequest):
        try:
            from tts_service import synthesize_speech_sarvam
            from tour_guide_service import generate_poi_story

            narration_text = req.text
            if not narration_text or len(narration_text.strip()) == 0:
                if req.place_name:
                    narration_text = generate_poi_story(req.place_name, req.category or "attraction", req.address or "")
                else:
                    return {"status": "error", "message": "Either text or place_name must be provided.", "audio_base64": None}

            audio_b64 = synthesize_speech_sarvam(
                text=narration_text,
                target_language_code=req.language or "hi-IN",
                speaker=req.speaker or "ritu",
                poi_id=req.place_id,
                max_chars=2000,   # tour-guide narration
            )
            return {
                "status": "ok" if audio_b64 else "unavailable",
                "story": narration_text,
                "audio_base64": audio_b64
            }
        except Exception as e:
            print(f"[TTS SPEAK ERROR]: {e}", flush=True)
            return {"status": "error", "message": str(e), "audio_base64": None}

    return router
