# Persian TTS model evaluation

Research snapshot: 2026-12-31. Re-check model cards, files, and licenses before each release.

## Primary candidate: tiny-ava v2

Model: https://huggingface.co/mehdi-hf/tiny-ava
Source project: https://github.com/mallahyari/tiny-ava

- Persian + English ONNX model, 34.4 MB.
- Model card reports CPU performance above real time.
- Persian female voices: Parisa (voice ID 0) and Mana (voice ID 2); Maya (ID 3) is English.
- CC BY 4.0 model weights require attribution.
- ONNX inputs include phoneme/token IDs, stress, voice, speed, pitch shift and pitch range.
- A Persian G2P frontend is required. The model card links a small Persian G2P model; its compatibility and quality must be tested with the exact ONNX release.

## Secondary candidate: alifthi Persian TTS

Model: https://huggingface.co/alifthi/persian-TTS

- Persian VITS with ONNX and TensorFlow Lite formats.
- 22.05 kHz output and seven speaker IDs are documented.
- Requires espeak-ng Persian phonemization and the matching frontend.
- CC BY 4.0; attribution is required.
- Keep as a comparison candidate only; do not assume its speakers are better without listening tests.

## Engineering decision

The product requirement is now **one or more natural Persian female voices**. A male voice is not required for the first release.

Implement tiny-ava v2 first, exposing two selectable Persian voices:
- `parisa` -> model voice ID 0
- `mana` -> model voice ID 2

Keep the model behind a backend interface so it can be replaced without changing the public API. Before calling the backend production-ready, test Persian names, dates, numbers, punctuation, ezafe, the letter ژ, long paragraphs, and mixed Persian/English text. Record real latency and listen to generated WAV files on target Android hardware.

Required attribution for model weights: "Powered by tiny-ava (Mehdi Allahyari / OncillaAI)" with a link to https://huggingface.co/mehdi-hf/tiny-ava.

The API must not claim synthesis is available until the ONNX model and compatible G2P frontend are downloaded, integrated, and tested end to end.
