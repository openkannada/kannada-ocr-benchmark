# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""EasyOCR with its Kannada recognizer, on the Apple GPU (MPS) when there is one."""

from __future__ import annotations

import os
from pathlib import Path

from . import System
from .layout import box_from_polygon, lines_from_boxes

MODEL_DIR = Path(os.environ.get("KOCR_BENCH_MODELS", "data/models")) / "easyocr"


class EasyOCR:
    def __init__(self) -> None:
        import easyocr

        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        self.reader = easyocr.Reader(
            ["kn", "en"], gpu=True, model_storage_directory=str(MODEL_DIR), verbose=False
        )
        self.details = {"device": str(self.reader.device)}

    def __call__(self, image: Path) -> str:
        results = self.reader.readtext(str(image), detail=1, paragraph=False)
        return lines_from_boxes([box_from_polygon(points, text) for points, text, _ in results])


SYSTEM = System(
    key="easyocr",
    label="EasyOCR 1.7.2, Kannada and English",
    kind="local",
    license="Apache-2.0",
    details={"package": "easyocr==1.7.2", "languages": "kn,en"},
    load=EasyOCR,
)
