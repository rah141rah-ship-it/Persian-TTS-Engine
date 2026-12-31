"""Text normalization utilities for Persian speech preparation."""

from __future__ import annotations

import re

_ARABIC_TO_PERSIAN = str.maketrans({
    "ي": "ی",
    "ى": "ی",
    "ك": "ک",
    "ۀ": "هٔ",
})
_PERSIAN_TO_LATIN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
_ARABIC_TO_LATIN_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

_HORIZONTAL_SPACE = re.compile(r"[ \t\u00a0\u2007\u202f]+")
_SPACE_BEFORE_PUNCTUATION = re.compile(r"[ \t]*([،؛:!?؟,.])")
_SPACE_AFTER_PUNCTUATION = re.compile(r"([،؛:!?؟,.])(?=[^\s])")


def normalize_persian_text(text: str, *, latin_digits: bool = True) -> str:
    """Normalize Persian letters, whitespace and punctuation."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    result = text.translate(_ARABIC_TO_PERSIAN)
    if latin_digits:
        result = result.translate(_PERSIAN_TO_LATIN_DIGITS)
        result = result.translate(_ARABIC_TO_LATIN_DIGITS)

    result = result.replace("\r\n", "\n").replace("\r", "\n")
    result = _HORIZONTAL_SPACE.sub(" ", result)
    result = re.sub(r" *\n *", "\n", result)
    result = _SPACE_BEFORE_PUNCTUATION.sub(r"\1", result)
    result = _SPACE_AFTER_PUNCTUATION.sub(r"\1 ", result)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


def normalize_for_speech(text: str) -> str:
    """Normalize text for speech and preserve Persian/Arabic digit forms."""
    return normalize_persian_text(text, latin_digits=False)
