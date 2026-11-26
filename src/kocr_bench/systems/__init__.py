# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""OCR systems under test. Each reads 1 page image and returns its text, lines in reading order."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


class Recognizer(Protocol):
    def __call__(self, image: Path) -> str: ...


@dataclass(frozen=True)
class System:
    key: str
    label: str
    kind: str
    """"local" runs on this machine; "vendor" is a paid API and needs an approved key."""
    license: str
    details: dict[str, str] = field(default_factory=dict)
    load: Callable[[], Recognizer] | None = None


def registry(tessdata: Path) -> dict[str, System]:
    from . import dots, easy, indicphoto, lipignani, surya, tesseract, vendors

    systems = [
        *tesseract.systems(tessdata),
        easy.SYSTEM,
        surya.SYSTEM,
        indicphoto.SYSTEM,
        dots.SYSTEM,
        lipignani.SYSTEM,
        *vendors.SYSTEMS,
    ]
    return {s.key: s for s in systems}
