from persian_tts.engine import (
    PUNCTUATION,
    VOICE_IDS,
    PersianTTSEngine,
)


def test_voice_ids_match_tiny_ava_v2() -> None:
    assert VOICE_IDS == {"parisa": 0, "mana": 2}


def test_byt5_encoding_uses_utf8_bytes_and_eos() -> None:
    encoded = PersianTTSEngine._byt5_encode("آ")
    assert encoded.tolist() == [3 + b for b in "آ".encode("utf-8")] + [1]


def test_byt5_decode_round_trip() -> None:
    encoded = PersianTTSEngine._byt5_encode("سلام")
    assert PersianTTSEngine._byt5_decode(encoded[:-1].tolist()) == "سلام"


def test_punctuation_includes_persian_folded_marks() -> None:
    assert "," in PUNCTUATION
    assert "?" in PUNCTUATION
    assert ";" in PUNCTUATION


def test_repr1_maps_persian_zh_sound() -> None:
    words = PersianTTSEngine._repr1_words("zh")
    assert words == [[("ʒ", 0)]]
