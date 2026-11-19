# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The one text normalization applied to every reference and every system output before scoring.

1. NFC.
2. Zero-width characters removed: ZWSP, ZWNJ, ZWJ, word joiner, BOM and soft hyphen.
3. A Kannada zero (೦) or Latin o written right after a Kannada letter or sign becomes the anusvara
   (ಂ). They look the same in print, and Wikisource proofreaders often type them; this is rule L1
   of the kannadi normalization profile.
4. A hyphen that ends a printed line joins the word across the break.
5. All whitespace collapses to single spaces.

Nothing else changes: Kannada and ASCII digits stay distinct, punctuation stays, and old letters
such as ೞ and ಱ stay.
"""

from __future__ import annotations

import re
import unicodedata

NAME = "nfc-zw-anusvara-v1"
ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"))
ANUSVARA_LOOKALIKE = re.compile(r"(?<=[\u0c80-\u0ce5])[\u0ce6o]")
LINE_END_HYPHEN = re.compile(r"(?<=\S)[-\u2010\u2011]\s*\n\s*(?=\S)")
WHITESPACE = re.compile(r"\s+")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).translate(ZERO_WIDTH)
    text = ANUSVARA_LOOKALIKE.sub("\u0c82", text)
    text = LINE_END_HYPHEN.sub("", text)
    return WHITESPACE.sub(" ", text).strip()
