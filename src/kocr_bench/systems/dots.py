# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""dots.mocr, rednote-hilab's 3B document OCR model, as the 8-bit MLX build on Apple Silicon."""

from __future__ import annotations

import os
from pathlib import Path

from . import System

MODEL_DIR = Path(os.environ.get("KOCR_BENCH_MODELS", "data/models")).resolve() / "hf"
REPO = "mlx-community/dots.mocr-8bit"
REVISION = "6d9e750ba44cf99e3c608cfdf47e59df209dce13"
PROMPT = "Extract the text content from this image."
"""The plain-text OCR prompt from the dots.ocr model card."""
MAX_TOKENS = 4096


def strip_markup(text: str) -> str:
    """Drops the code fences and end tokens the model sometimes wraps around plain text."""
    text = text.strip()
    for token in ("<|endoftext|>", "<|im_end|>", "</s>"):
        text = text.replace(token, "")
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


class Dots:
    def __init__(self) -> None:
        os.environ.setdefault("HF_HUB_CACHE", str(MODEL_DIR))
        from huggingface_hub import snapshot_download
        from mlx_vlm import load
        from mlx_vlm.prompt_utils import apply_chat_template

        path = snapshot_download(REPO, revision=REVISION)
        self.model, self.processor = load(path)
        self.prompt = apply_chat_template(self.processor, self.model.config, PROMPT, num_images=1)

    def __call__(self, image: Path) -> str:
        from mlx_vlm import generate

        result = generate(
            self.model,
            self.processor,
            self.prompt,
            [str(image)],
            max_tokens=MAX_TOKENS,
            temperature=0.0,
            verbose=False,
        )
        return strip_markup(result.text)


SYSTEM = System(
    key="dots-mocr",
    label="dots.mocr, 8-bit MLX build",
    kind="local",
    license="MIT, with a supplementary agreement",
    details={"model": REPO, "model_revision": REVISION, "package": "mlx-vlm==0.8.0", "prompt": PROMPT},
    load=Dots,
)
