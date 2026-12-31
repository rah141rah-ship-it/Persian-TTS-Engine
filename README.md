# Persian TTS Engine

Persian text processing and pluggable offline/online text-to-speech backends.

## Current milestone
This release adds Persian text normalization, a FastAPI service, and automated tests.
Audio synthesis is NOT implemented yet. WAV/MP3 output and voice backends are future milestones.

## Run locally
Python 3.10+:

    python -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    uvicorn persian_tts.api:app --host 0.0.0.0 --port 8000

API documentation: http://127.0.0.1:8000/docs

## Endpoints
- GET /health
- POST /v1/prepare-text

Example request:
    {"text":"سلام   دنيا! شماره ۱۲۳","latin_digits":false}

The response includes original, normalized, and speech_text values.
Set latin_digits to true to convert Persian and Arabic digits to Latin digits.
Speech text preserves the original digit script by default.

## Roadmap
1. Persian text normalization and API foundation.
2. Evaluate Persian-capable offline TTS models and voice quality.
3. Add WAV synthesis and optional MP3 encoding.
4. Add an online provider adapter behind the same API.
5. Add Android client and deployment instructions.

Model selection will consider Persian pronunciation, licensing, hardware needs, and reproducibility.
