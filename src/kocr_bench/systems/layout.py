# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Text lines from word or segment boxes, for recognizers that return boxes without reading order."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class Box:
    left: float
    top: float
    right: float
    bottom: float
    text: str

    @property
    def middle(self) -> float:
        return (self.top + self.bottom) / 2

    @property
    def height(self) -> float:
        return self.bottom - self.top


def lines_from_boxes(boxes: Sequence[Box]) -> str:
    """Joins boxes whose vertical middles are within half a typical box height into 1 line,
    left to right, and orders lines top to bottom. 1 column only."""
    boxes = [b for b in boxes if b.text.strip()]
    if not boxes:
        return ""
    tolerance = median(b.height for b in boxes) / 2
    lines: list[list[Box]] = []
    for box in sorted(boxes, key=lambda b: b.middle):
        if lines and abs(box.middle - median(b.middle for b in lines[-1])) <= tolerance:
            lines[-1].append(box)
        else:
            lines.append([box])
    return "\n".join(" ".join(b.text.strip() for b in sorted(line, key=lambda b: b.left)) for line in lines)


def box_from_polygon(points: Sequence[Sequence[float]], text: str) -> Box:
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return Box(min(xs), min(ys), max(xs), max(ys), text)
