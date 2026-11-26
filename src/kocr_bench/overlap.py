# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""How much gold reference text appears in a training text corpus, as shared 20-character windows."""

from __future__ import annotations

from collections.abc import Iterable

from .normalize import normalize

WIDTH = 20


def windows(text: str, width: int = WIDTH) -> set[str]:
    """Every `width`-character window of the normalized text, with spaces removed."""
    compact = normalize(text).replace(" ", "")
    return {compact[i : i + width] for i in range(len(compact) - width + 1)}


def shared_share(pages: dict[str, str], corpus_lines: Iterable[str]) -> dict[str, float]:
    """Per page, the share of its windows that also occur in any corpus line."""
    page_windows = {page_id: windows(text) for page_id, text in pages.items()}
    wanted = set().union(*page_windows.values())
    found: set[str] = set()
    for line in corpus_lines:
        found |= windows(line) & wanted
    return {page_id: (len(ws & found) / len(ws) if ws else 0.0) for page_id, ws in page_windows.items()}
