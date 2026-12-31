"""HTTP API for Persian text preparation and offline speech synthesis."""
from functools import lru_cache
from io import BytesIO
import wave

import numpy as np
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

from .text import normalize_for_speech, normalize_persian_text

app = FastAPI(
    title="Persian TTS Engine",
    version="0.2.0",
    description="Persian text normalization and offline Tiny-AVA speech synthesis.",
)


class PrepareTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)
    latin_digits: bool = False


class PrepareTextResponse(BaseModel):
    original: str
    normalized: str
    speech_text: str


class SynthesizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5_000)
    voice: str = Field(default="parisa", pattern="^(parisa|mana)$")
    speed: float = Field(default=1.0, ge=0.6, le=1.4)
    pitch_shift: float = Field(default=0.0, ge=-6.0, le=6.0)
    pitch_range: float = Field(default=1.05, ge=0.7, le=1.4)


@lru_cache(maxsize=1)
def get_engine():
    from .engine import PersianTTSEngine
    return PersianTTSEngine()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "persian-tts-engine"}


@app.post("/v1/prepare-text", response_model=PrepareTextResponse)
def prepare_text(request: PrepareTextRequest) -> PrepareTextResponse:
    normalized = normalize_persian_text(
        request.text, latin_digits=request.latin_digits
    )
    return PrepareTextResponse(
        original=request.text,
        normalized=normalized,
        speech_text=normalize_for_speech(request.text),
    )


@app.post("/v1/synthesize", responses={200: {"content": {"audio/wav": {}}}})
def synthesize(request: SynthesizeRequest) -> Response:
    """Return mono 24 kHz PCM16 WAV audio."""
    try:
        engine = get_engine()
        samples = engine.synthesize(
            normalize_for_speech(request.text),
            voice=request.voice,
            speed=request.speed,
            pitch_shift=request.pitch_shift,
            pitch_range=request.pitch_range,
        )
        audio = BytesIO()
        pcm = (np.clip(samples, -1.0, 1.0) * 32767.0).astype("<i2")
        with wave.open(audio, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(24_000)
            wav.writeframes(pcm.tobytes())
        return Response(
            content=audio.getvalue(),
            media_type="audio/wav",
            headers={"Content-Disposition": 'attachment; filename="persian-speech.wav"'},
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
