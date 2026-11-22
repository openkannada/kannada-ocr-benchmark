# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Normalization through the `kannadi normalize` command, to check that rankings do not depend on
the benchmark's own normalization."""

from __future__ import annotations

import subprocess
import unicodedata
from collections.abc import Callable, Iterable
from pathlib import Path

from .normalize import LINE_END_HYPHEN, WHITESPACE


def kannadi_normalizer(binary: Path, texts: Iterable[str], form: str = "canonical") -> Callable[[str], str]:
    """Normalizes every text in 1 call to `kannadi normalize --form <form>`, after joining
    line-end hyphens and turning line breaks into spaces, and returns a lookup that collapses
    whitespace. Joiners are left as kannadi leaves them."""
    flat = sorted({LINE_END_HYPHEN.sub("", t).replace("\n", " ").replace("\r", " ") for t in texts})
    out = subprocess.run(
        [str(binary), "normalize", "--form", form],
        input="\n".join(flat) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split("\n")
    if len(out) != len(flat) + 1 or out[-1] != "":
        raise ValueError(f"kannadi returned {len(out) - 1} lines for {len(flat)} texts")
    table = dict(zip(flat, out[:-1], strict=True))

    def prepare(text: str) -> str:
        key = LINE_END_HYPHEN.sub("", text).replace("\n", " ").replace("\r", " ")
        return WHITESPACE.sub(" ", unicodedata.normalize("NFC", table[key])).strip()

    return prepare
