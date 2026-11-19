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
REVISION = "eb78671ae9af9bdddfac2e25507c55337b6098e2"
MMPROJ_FILE = "surya-2.5-mmproj.gguf"
MODEL_FILE = "surya-2.5-Q8_0.gguf"
"""The 8-bit file, 0.63 GB against 1.18 GB, to stay within this machine's disk budget."""


class Surya:
    def __init__(self) -> None:
        os.environ.setdefault("HF_HUB_CACHE", str(MODEL_DIR))
        os.environ.setdefault("SURYA_INFERENCE_BACKEND", "llamacpp")
        from huggingface_hub import hf_hub_download

        for variable, file in (("MODEL", MODEL_FILE), ("MMPROJ", MMPROJ_FILE)):
            path = hf_hub_download(REPO, file, revision=REVISION)
            os.environ.setdefault(f"SURYA_GGUF_LOCAL_{variable}_PATH", path)
        from surya import RecognitionPredictor, SuryaInferenceManager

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
        "model_revision": REVISION,
        "backend": "llama.cpp llama-server",
    },
    load=Surya,
)
