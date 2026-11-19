# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Surya 2.5, Datalab's document OCR model, through its own package and a local llama-server."""

from __future__ import annotations

import os
from pathlib import Path

from ..htmltext import html_text
from . import System

MODEL_DIR = Path(os.environ.get("KOCR_BENCH_MODELS", "data/models")).resolve() / "hf"
REPO = "datalab-to/surya-ocr-2.5-gguf"
REVISION = "main"
MODEL_FILE = "surya-2.5-Q8_0.gguf"
"""The 8-bit file, 0.63 GB against 1.18 GB, to stay within this machine's disk budget."""


class Surya:
    def __init__(self) -> None:
        os.environ.setdefault("HF_HUB_CACHE", str(MODEL_DIR))
        os.environ.setdefault("SURYA_INFERENCE_BACKEND", "llamacpp")
        os.environ.setdefault("SURYA_GGUF_MODEL_FILE", MODEL_FILE)
        from huggingface_hub import model_info
        from surya import RecognitionPredictor, SuryaInferenceManager

        self.details = {"model_revision": model_info(REPO, revision=REVISION).sha or ""}
        self.manager = SuryaInferenceManager()
        self.predict = RecognitionPredictor(self.manager)

    def __call__(self, image: Path) -> str:
        from PIL import Image

        page = self.predict([Image.open(image).convert("RGB")])[0]
        blocks = sorted((b for b in page.blocks if not b.skipped), key=lambda b: b.reading_order)
        return "\n".join(html_text(b.html) for b in blocks)


SYSTEM = System(
    key="surya",
    label="Surya 2.5, 8-bit (surya-ocr 0.24.0), full-page mode",
    kind="local",
    license="code Apache-2.0; weights modified AI Pubs Open Rail-M",
    details={
        "package": "surya-ocr==0.24.0",
        "model": REPO,
        "model_file": MODEL_FILE,
        "backend": "llama.cpp llama-server",
    },
    load=Surya,
)
