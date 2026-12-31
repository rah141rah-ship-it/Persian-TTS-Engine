# Tiny-AVA v2 integration contract

Status: source-code audit completed; integration and audio generation are not yet tested.

## Selected Persian voices

The upstream Tiny-AVA v2 frontend defines the unified voice order as:

- `parisa`: voice index 0 (Persian female)
- `voa_man`: voice index 1 (not selected)
- `mana`: voice index 2 (Persian female, studio-recorded)
- `en_f2`: voice index 3 (English; not selected)

The project exposes only `parisa` and `mana` in its first user interface. Do not expose the English voice as Persian.

## Inference pipeline

The upstream implementation uses three ONNX sessions:

1. Persian G2P encoder: `g2p_encoder.onnx`
2. Persian G2P decoder: `g2p_decoder.onnx`
3. Tiny-AVA v2 acoustic/waveform model: `tiny-ava-v2.onnx`

The G2P model is the ONNX export of the Persian ByT5-based frontend. Its input is UTF-8 bytes encoded as ByT5 token IDs (each byte + 3, followed by EOS ID 1); the decoder produces Repr. 1 phoneme strings. These are mapped to IPA, then to Tiny-AVA's 84-symbol inventory and stress values. This mapping is part of the model contract and must be ported faithfully; a generic Persian transliterator is not a substitute.

The TTS session inputs are:

- `tokens`: int64 [1, token_count]
- `stress`: int64 [1, token_count]
- `voice`: int64 [1], with Parisa=0 and Mana=2
- `speed`: float32 [1]
- `pitch_shift`: float32 [1]
- `pitch_range`: float32 [1]

The audio output is float waveform data at 24,000 Hz. The upstream browser worker normalizes peak amplitude and returns WAV-compatible PCM data to its UI layer.

## Reference implementation and model assets

Reference code: https://github.com/mallahhyari/tiny-ava (canonical repository: https://github.com/mallahhyari/tiny-ava)

Canonical source paths:
- `demo/worker.js` — full G2P + TTS inference pipeline and ONNX Runtime Web integration
- `demo/assets/tiny-ava-v2.json` — exact symbol inventory, sample rate, input/output names
- `demo/assets/g2p/g2p_encoder.onnx`
- `demo/assets/g2p/g2p_decoder.onnx`
- `demo/assets/tiny-ava-v2.onnx`

The reference worker uses ONNX Runtime Web 1.20.1 and runs with the WASM execution provider. This is a strong fit for a static, browser-first client on Android and avoids assuming that Python `onnxruntime` wheels are available in Termux.

## Licensing and attribution

- Tiny-AVA model weights: CC BY 4.0. Include attribution: "Powered by tiny-ava (Mehdi Allahyari / OncillaAI)" and link to https://huggingface.co/mehdi-hf/tiny-ava.
- Tiny-AVA reference code: Apache-2.0. Preserve its license and notices when copying or adapting code.
- Persian G2P model: MIT. Preserve the relevant license notice.

Do not commit binary model weights to this repository. Fetch them at runtime from the upstream model hosting, cache them locally in the browser, and display download/cache status.

## Implementation decision

Keep the existing Python text-normalization/API foundation. Implement the first actual synthesis client as a static browser app using the audited upstream ONNX Web pipeline. This is more reliable for the user's Android-only workflow than assuming a compatible Python ONNX Runtime installation in Termux. A server-side Python adapter can follow after the same phoneme and waveform contract is implemented and tested.

## Acceptance tests still required

- Load all three ONNX sessions successfully.
- Generate non-empty 24 kHz audio for a short Persian sentence with each selected voice.
- Export and replay a WAV file.
- Verify Persian text containing ZWNJ, punctuation, digits, and ezafe.
- Test first-run model download and second-run offline operation.
- Verify all model/code attribution and license notices in the deployed UI.

No synthesis, APK, or browser test is claimed as complete by this document.
