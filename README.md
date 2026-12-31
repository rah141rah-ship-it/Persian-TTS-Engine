# Persian TTS Engine

A Persian text-to-speech project with a lightweight browser client and a Python API foundation.

## Browser prototype

A first browser-based synthesis prototype is available in `web/`. It uses the Tiny-AVA v2 ONNX model with Persian G2P ONNX encoder/decoder assets, and exposes two Persian female voices:

- `parisa` — voice index 0
- `mana` — voice index 2

The browser client runs inference with ONNX Runtime Web (WASM), produces 24 kHz audio, supports playback, and exports WAV. Model binaries are fetched from their upstream hosts at runtime rather than committed to this repository. The first load requires an internet connection and downloads roughly 46 MB of model assets; subsequent offline use depends on browser cache availability.

**Important:** this is an initial integration, not yet a verified release. It still needs a real browser test on Android, successful model loading, Persian audio playback, WAV export verification, and offline reload testing.

### Run the browser prototype

Serve the `web/` directory over HTTPS or localhost (workers and browser storage require a secure context). For example, from the repository root:

    python -m http.server 8000

Then open `http://127.0.0.1:8000/web/` in a modern browser.

GitHub Pages deployment is configured through `.github/workflows/deploy-web.yml`. The repository's Pages source may need to be set to **GitHub Actions** in repository Settings → Pages before the first deployment.

### Model and code attribution

The Tiny-AVA v2 model weights are CC BY 4.0. The interface displays the required attribution: "Powered by tiny-ava (Mehdi Allahyari / OncillaAI)" and links to the model. The upstream inference worker is Apache-2.0; the Persian G2P model is MIT. See `docs/tiny-ava-integration.md` and `web/THIRD_PARTY_NOTICES.md`.

## Python API foundation

Python 3.10+:

    python -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    uvicorn persian_tts.api:app --host 0.0.0.0 --port 8000

API documentation: http://127.0.0.1:8000/docs

Current Python endpoints:
- `GET /health`
- `POST /v1/prepare-text`

The Python API provides Persian text preparation and an initial ONNX synthesis endpoint. The browser client remains the preferred first target for Android testing.

## Project status

1. Persian text normalization and API foundation — implemented.
2. Tiny-AVA v2 and Persian G2P integration — initial browser implementation added; testing pending.
3. Verified WAV generation and Android browser/offline testing — pending.
4. Python-side synthesis adapter — implemented in source; model execution and audio output verification pending.


## Python offline synthesis backend

The Python API now also has an initial ONNX Runtime synthesis adapter for the same two Persian voices:

- `parisa` — Tiny-AVA voice ID `0`
- `mana` — Tiny-AVA voice ID `2`

Download the model weights separately (they are not stored in Git):

```bash
python scripts/download_models.py
```

Install and run:

```bash
python -m pip install -e ".[dev]"
uvicorn persian_tts.api:app --host 0.0.0.0 --port 8000
```

Generate a WAV file:

```bash
curl -X POST http://127.0.0.1:8000/v1/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text":"سلام، حال شما چطور است؟","voice":"parisa"}' \
  --output parisa.wav
```

The endpoint returns mono, 24 kHz, 16-bit PCM WAV. Set `"voice":"mana"`
for the second voice. Model weights are CC BY 4.0 and require attribution:
**Powered by tiny-ava (Mehdi Allahyari / OncillaAI)**, with a link to
https://huggingface.co/mehdi-hf/tiny-ava.

**Verification status:** the Python integration has been committed, but it has
not yet been run with downloaded model weights. Successful synthesis, audio
quality, and runtime performance remain unverified. The Python ONNX Runtime
backend targets desktop/server Python environments; Termux/Android support is
not claimed yet. See `docs/voice-backend.md`.
