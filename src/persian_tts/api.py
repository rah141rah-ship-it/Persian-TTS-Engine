"""HTTP API for Persian text preparation."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .text import normalize_for_speech, normalize_persian_text

app = FastAPI(
    title="Persian TTS Engine",
    version="0.1.0",
    description="Persian text preparation API. Audio synthesis is not included yet.",
)


class PrepareTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)
    latin_digits: bool = False


class PrepareTextResponse(BaseModel):
    original: str
    normalized: str
    speech_text: str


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
