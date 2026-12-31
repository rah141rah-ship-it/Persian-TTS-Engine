"""Offline Persian speech synthesis using tiny-ava v2 and persian-g2p-tiny.

Model files are downloaded separately; see scripts/download_models.py.
"""
from __future__ import annotations

import os
import wave
from pathlib import Path

import numpy as np
import onnxruntime as ort

SAMPLE_RATE = 24_000
VOICE_IDS = {"parisa": 0, "mana": 2}
MODEL_DIR = Path(os.getenv("PERSIAN_TTS_MODEL_DIR", "models"))
SYMBOLS = [
    "<pad>", "<bos>", "<eos>", "<sp>", "<unk>",
    ",", ".", "?", "!", ";", ":", '"', "'", "(", ")", "—", "…",
    "p", "b", "t", "d", "k", "ɡ", "f", "v", "θ", "ð", "s", "z", "ʃ", "ʒ", "h",
    "m", "n", "ŋ", "l", "ɹ", "j", "w", "tʃ", "dʒ", "ɾ", "ʔ", "q", "x", "r",
    "ə", "ɐ", "ɚ", "ᵻ", "ɪ", "i", "iː", "ɛ", "æ", "ʌ", "ɑː", "ɔ", "ɔː", "ʊ", "uː", "ɜː",
    "eɪ", "aɪ", "ɔɪ", "oʊ", "aʊ", "iə", "oː",
    "ɑːɹ", "ɔːɹ", "oːɹ", "ɪɹ", "ɛɹ", "ʊɹ", "aɪɚ", "aɪə", "əl", "n̩",
    "a", "e", "o", "u", "ɑ",
]
SYMBOL_TO_ID = {symbol: i for i, symbol in enumerate(SYMBOLS)}
PHONE_SET = set(SYMBOLS[17:])
VOWELS = set(SYMBOLS[46:])
REPR1_TO_IPA = {
    "a": "a", "A": "ɑ", "e": "e", "o": "o", "i": "i", "u": "u",
    "p": "p", "b": "b", "t": "t", "d": "d", "k": "k", "g": "ɡ",
    "q": "q", "?": "ʔ", "f": "f", "v": "v", "s": "s", "z": "z",
    "S": "ʃ", "Z": "ʒ", ";": "ʒ", "x": "x", "h": "h", "C": "tʃ",
    "j": "dʒ", "m": "m", "n": "n", "l": "l", "r": "r", "y": "j",
}
PUNCTUATION = set(",?!;:\"'()—…")


class ModelFilesMissing(RuntimeError):
    pass


class PersianTTSEngine:
    """Loads ONNX sessions once and synthesizes Persian speech to WAV."""

    def __init__(self, model_dir: Path = MODEL_DIR) -> None:
        self.model_dir = Path(model_dir)
        required = [
            "g2p_encoder.onnx", "g2p_decoder.onnx", "tiny-ava-v2.onnx"
        ]
        missing = [name for name in required if not (self.model_dir / name).is_file()]
        if missing:
            raise ModelFilesMissing(
                f"Missing model files in {self.model_dir}: {', '.join(missing)}. "
                "Run: python scripts/download_models.py"
            )
        options = ort.SessionOptions()
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        options.intra_op_num_threads = max(1, min(4, os.cpu_count() or 1))
        self.g2p_encoder = ort.InferenceSession(
            str(self.model_dir / "g2p_encoder.onnx"), options, providers=["CPUExecutionProvider"]
        )
        self.g2p_decoder = ort.InferenceSession(
            str(self.model_dir / "g2p_decoder.onnx"), options, providers=["CPUExecutionProvider"]
        )
        self.tts = ort.InferenceSession(
            str(self.model_dir / "tiny-ava-v2.onnx"), options, providers=["CPUExecutionProvider"]
        )

    @staticmethod
    def _byt5_encode(text: str) -> np.ndarray:
        return np.asarray([b + 3 for b in text.encode("utf-8")] + [1], dtype=np.int64)

    @staticmethod
    def _byt5_decode(ids: list[int]) -> str:
        data = bytes(i - 3 for i in ids if 3 <= i <= 258)
        return data.decode("utf-8", errors="replace").strip()

    def _g2p(self, text: str) -> str:
        ids = self._byt5_encode(text)
        mask = np.ones_like(ids)
        enc = self.g2p_encoder.run(
            ["encoder_hidden_states"],
            {"input_ids": ids[None, :], "attention_mask": mask[None, :]},
        )[0]
        decoder_ids = [0]
        for _ in range(256):
            logits = self.g2p_decoder.run(
                ["logits"],
                {
                    "decoder_input_ids": np.asarray([decoder_ids], dtype=np.int64),
                    "encoder_hidden_states": enc,
                    "encoder_attention_mask": mask[None, :],
                },
            )[0]
            next_id = int(np.argmax(logits[0, -1]))
            if next_id == 1:
                break
            decoder_ids.append(next_id)
        return self._byt5_decode(decoder_ids[1:])

    @staticmethod
    def _repr1_words(repr1: str) -> list[list[tuple[str, int]]]:
        result = []
        for raw in repr1.strip().split():
            suffix = ""
            stem = raw
            if raw.endswith("-ye") and len(raw) > 3:
                stem, suffix = raw[:-3], "ye"
            elif raw.endswith("-e") and len(raw) > 2:
                stem, suffix = raw[:-2], "e"
            stem = stem.replace("-", "")
            if len(stem) >= 2 and stem[0] == "?" and stem[1] in "aAeoiu":
                stem = stem[1:]
            phones: list[tuple[str, int]] = []
            i = 0
            while i < len(stem):
                if stem[i:i + 2] == "zh":
                    phones.append(("ʒ", 0))
                    i += 2
                    continue
                ipa = REPR1_TO_IPA.get(stem[i])
                if ipa:
                    phones.append((ipa, 0))
                i += 1
            for i in range(len(phones) - 1, -1, -1):
                if phones[i][0] in VOWELS:
                    phones[i] = (phones[i][0], 1)
                    break
            for ch in suffix:
                ipa = REPR1_TO_IPA.get(ch)
                if ipa:
                    phones.append((ipa, 2 if ipa in VOWELS else 0))
            if phones:
                result.append(phones)
        return result

    def _tokenize(self, text: str) -> tuple[np.ndarray, np.ndarray]:
        text = (text.replace("،", ",").replace("؟", "?").replace("؛", ";")
                .replace("«", '"').replace("»", '"'))
        chunks: list[tuple[bool, object]] = []
        start = 0
        for i, char in enumerate(text):
            if char in PUNCTUATION:
                segment = text[start:i].strip()
                if segment:
                    chunks.append((False, self._repr1_words(self._g2p(segment))))
                chunks.append((True, char))
                start = i + 1
        tail = text[start:].strip()
        if tail:
            chunks.append((False, self._repr1_words(self._g2p(tail))))

        symbols = ["<bos>"]
        stress = [0]
        for is_punct, value in chunks:
            if is_punct:
                mark = str(value)
                if mark in SYMBOL_TO_ID and symbols[-1] != mark:
                    symbols.append(mark)
                    stress.append(0)
                continue
            for word in value:
                if symbols[-1] in PHONE_SET or symbols[-1] == "<unk>":
                    symbols.append("<sp>")
                    stress.append(0)
                for phone, level in word:
                    symbols.append(phone if phone in PHONE_SET else "<unk>")
                    stress.append(level if phone in PHONE_SET else 0)
        symbols.append("<eos>")
        stress.append(0)
        if not any(symbol in PHONE_SET for symbol in symbols):
            raise ValueError("No pronounceable Persian text was found.")
        return (
            np.asarray([[SYMBOL_TO_ID[s] for s in symbols]], dtype=np.int64),
            np.asarray([stress], dtype=np.int64),
        )

    def synthesize(
        self, text: str, voice: str = "parisa", speed: float = 1.0,
        pitch_shift: float = 0.0, pitch_range: float = 1.05,
    ) -> np.ndarray:
        voice_key = voice.strip().lower()
        if voice_key not in VOICE_IDS:
            raise ValueError("voice must be 'parisa' or 'mana'")
        if not 0.6 <= speed <= 1.4:
            raise ValueError("speed must be between 0.6 and 1.4")
        if not -6.0 <= pitch_shift <= 6.0:
            raise ValueError("pitch_shift must be between -6 and 6")
        if not 0.7 <= pitch_range <= 1.4:
            raise ValueError("pitch_range must be between 0.7 and 1.4")
        tokens, stress = self._tokenize(text)
        audio = self.tts.run(
            ["audio"],
            {
                "tokens": tokens,
                "stress": stress,
                "voice": np.asarray([VOICE_IDS[voice_key]], dtype=np.int64),
                "speed": np.asarray([speed], dtype=np.float32),
                "pitch_shift": np.asarray([pitch_shift * 0.058], dtype=np.float32),
                "pitch_range": np.asarray([pitch_range], dtype=np.float32),
            },
        )[0]
        samples = np.asarray(audio, dtype=np.float32).reshape(-1)
        peak = float(np.max(np.abs(samples))) if samples.size else 0.0
        if peak > 0.99:
            samples = samples * (0.99 / peak)
        return samples

    def write_wav(self, samples: np.ndarray, destination: str | Path) -> Path:
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        pcm = (np.clip(samples, -1.0, 1.0) * 32767.0).astype("<i2")
        with wave.open(str(path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(SAMPLE_RATE)
            wav.writeframes(pcm.tobytes())
        return path
