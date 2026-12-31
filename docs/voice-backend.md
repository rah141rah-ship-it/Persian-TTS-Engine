# Voice backend

The first synthesis backend uses the unified **tiny-ava v2** ONNX model and
**persian-g2p-tiny** ONNX encoder/decoder. Persian voices:

| API voice | Model voice ID |
|---|---:|
| `parisa` | 0 |
| `mana` | 2 |

The English-only Maya voice is intentionally not exposed by this Persian API.

## Download model weights

Model weights are intentionally excluded from Git. From the repository root:

```bash
python scripts/download_models.py
```

The downloader places three files in `models/`:
- `tiny-ava-v2.onnx`
- `g2p_encoder.onnx`
- `g2p_decoder.onnx`

The model weights are licensed CC BY 4.0. Include this attribution in
redistributions and user-facing product documentation:

> Powered by tiny-ava (Mehdi Allahyari / OncillaAI)

Model: https://huggingface.co/mehdi-hf/tiny-ava

## Run the API

```bash
python -m pip install -e ".[dev]"
uvicorn persian_tts.api:app --host 0.0.0.0 --port 8000
```

Generate WAV audio:

```bash
curl -X POST http://127.0.0.1:8000/v1/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text":"سلام، حال شما چطور است؟","voice":"parisa"}' \
  --output parisa.wav
```

Set `"voice":"mana"` to use Mana. The endpoint returns mono, 24 kHz,
16-bit PCM WAV. Speed, pitch_shift, and pitch_range are optional.

## Platform note

The initial backend targets a normal Python environment with ONNX Runtime
wheels (Linux/macOS/Windows). Android Termux is not yet a supported runtime
for this backend; do not assume `pip install onnxruntime` will work there.
The mobile integration will be handled as a separate Android client/backend
decision after server-side inference is verified.
