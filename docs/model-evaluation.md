# Persian TTS model evaluation

Research snapshot: 2026-12-31. Re-check model cards, files, and licenses before each release.

## Candidate A: tiny-ava v2

Model: https://huggingface.co/mehdi-hf/tiny-ava
Source project: https://github.com/mallahyari/tiny-ava

- Persian + English ONNX model, approximately 34.4 MB.
- Reported CPU performance is above real time.
- Two Persian voices are documented: Parisa and Mana; both are female.
- CC BY 4.0 weights require attribution.
- The ONNX interface expects phoneme/token IDs and stress values, so a compatible Persian G2P frontend is required.
- Good candidate for a lightweight offline/mobile voice, but it does not satisfy the male Persian voice requirement by itself.

## Candidate B: alifthi Persian TTS

Model: https://huggingface.co/alifthi/persian-TTS

- Persian VITS with ONNX and TensorFlow Lite formats.
- 22.05 kHz output and seven speaker IDs are documented.
- Requires espeak-ng Persian phonemization and the matching frontend.
- CC BY 4.0; attribution is required.
- The model card does not clearly document the gender and quality of each speaker ID. Do not label a speaker male/female until samples are listened to and verified.

## Candidate C: ParsVoice XTTS-v2 fine-tune

Model: https://huggingface.co/MohammadJRanjbar/ParsVoice-XTTS

- Persian fine-tune of XTTS-v2 and described as multi-speaker.
- Voice cloning is described in the model card.
- Likely more demanding to host than the small ONNX candidates.
- Verify model license, inference dependencies, hardware requirements, and sample quality before production use.

## Engineering decision

Do not hard-code a single model into the API. Keep a backend interface so the same API can route to:
1. A lightweight offline Persian model.
2. A separate male-voice backend once a suitable speaker is verified.
3. An online provider when configured.

The first practical offline experiment should compare real WAV samples from tiny-ava Parisa/Mana and the seven alifthi speaker IDs using the same Persian test sentences. Measure pronunciation, naturalness, latency, memory use, and licensing. No model is declared production-ready based on its model card alone.
