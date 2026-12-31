# Initial voice decision

Date: 2026-12-31

The first release will use Persian female voices only. A male voice is not required.

## Selected target

Use tiny-ava v2 as the first offline model candidate:
- Parisa: voice ID 0
- Mana: voice ID 2
- Maya (voice ID 3) is English and is not exposed as a Persian voice.

Model: https://huggingface.co/mehdi-hf/tiny-ava

The model is 34.4 MB in ONNX format and is described by its publisher as an offline Persian/English model. Its weights use CC BY 4.0 and require attribution:
"Powered by tiny-ava (Mehdi Allahyari / OncillaAI)" with a link to the model page.

## Integration requirements

1. Obtain the ONNX model and its matching configuration.
2. Integrate a compatible Persian grapheme-to-phoneme (G2P) frontend.
3. Implement inference with ONNX Runtime.
4. Export generated mono audio as 24 kHz WAV.
5. Expose voice selection as `parisa` or `mana`.
6. Test pronunciation, naturalness, speed, memory use, and Android compatibility.

Do not mark synthesis complete until a real Persian input has been converted into a playable WAV and verified. MP3 encoding can follow WAV.

## Product scope

The API remains provider/backend based. The first usable offline backend is the priority; online synthesis can be added later without changing the text normalization API.
