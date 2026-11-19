# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Scan quality measures that need no OCR, so that choosing degraded pages favors no system."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


@dataclass(frozen=True)
class ScanQuality:
    line_pitch: float
    """Distance between text lines in pixels; small means low resolution."""
    contrast: float
    """Median paper gray level minus median ink gray level, 0 to 255; small means faded."""
    speckle: float
    """Share of ink blobs of 1 or 2 pixels: dust, grain and broken strokes."""

    def as_dict(self) -> dict[str, float]:
        return {k: round(v, 3) for k, v in asdict(self).items()}


def otsu(gray: np.ndarray) -> int:
    hist = np.bincount(gray.ravel(), minlength=256).astype(float)
    total = hist.sum()
    weights = np.cumsum(hist)
    means = np.cumsum(hist * np.arange(256))
    between = (means[-1] * weights - means * total) ** 2 / np.maximum(weights * (total - weights), 1)
    return int(np.argmax(between))


def line_pitch(ink: np.ndarray) -> float:
    """The period of the row ink profile: the highest autocorrelation peak after its first trough,
    in the middle half of the page's width."""
    rows = ink[:, ink.shape[1] // 4 : 3 * ink.shape[1] // 4].mean(axis=1)
    rows = rows - rows.mean()
    if not rows.any():
        return 0.0
    corr = np.correlate(rows, rows, mode="full")[len(rows) - 1 :]
    corr = corr[: min(len(corr), 300)]
    rising = np.flatnonzero(np.diff(corr) > 0)
    if not rising.size:
        return 0.0
    trough = int(rising[0])
    return float(trough + np.argmax(corr[trough:]))


def measure(path: Path) -> ScanQuality:
    gray = np.asarray(Image.open(path).convert("L"))
    h, w = gray.shape
    gray = gray[h // 20 : h - h // 20, w // 20 : w - w // 20]
    ink = gray <= otsu(gray)
    labels, count = ndimage.label(ink)
    sizes = np.bincount(labels.ravel())[1:]
    return ScanQuality(
        line_pitch=line_pitch(ink.astype(float)),
        contrast=float(np.median(gray[~ink]) - np.median(gray[ink])) if ink.any() and (~ink).any() else 0.0,
        speckle=float((sizes <= 2).sum() / count) if count else 0.0,
    )
