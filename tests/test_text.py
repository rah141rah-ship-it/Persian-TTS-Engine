import pytest

from persian_tts.text import normalize_for_speech, normalize_persian_text


def test_arabic_letters_are_normalized():
    assert normalize_persian_text("سلام دنيا، كتاب") == "سلام دنیا، کتاب"


def test_digits_can_be_preserved_for_speech():
    assert normalize_for_speech("شماره ۱۲۳ و ٤٥") == "شماره ۱۲۳ و ٤٥"


def test_digits_can_be_converted_to_latin():
    assert normalize_persian_text("۱۲۳ ٤٥٦") == "123 456"


def test_whitespace_and_punctuation_are_cleaned():
    assert normalize_persian_text("سلام   دنیا ؟خوبی") == "سلام دنیا؟ خوبی"


def test_newlines_and_zwnj_are_preserved():
    assert normalize_persian_text("می‌روم  \n\n خانه") == "می‌روم\n\nخانه"


def test_non_string_is_rejected():
    with pytest.raises(TypeError):
        normalize_persian_text(None)  # type: ignore[arg-type]
