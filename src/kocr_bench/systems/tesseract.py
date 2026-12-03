# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Tesseract 5 with the stock `kan` model and with Open Kannada's fine-tune of it."""

from __future__ import annotations

import hashlib
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

from . import System

MODELS = {
    "kan": {
        "sha256": "6f195e0f33f0ec5118c97eff777ed70ac453d67c32bf06a43f79dab875f8ebfe",
        "url": "https://github.com/tesseract-ocr/tessdata_best/raw/"
        "9ddc24e750eec0994223a9edc3fcb434a2244f3b/kan.traineddata",
        "license": "Apache-2.0",
        "label": "Tesseract, stock kan (tessdata_best)",
    },
    "kan_tessdata": {
        "sha256": "4d12e444d7b895cd8056b0ff3b56e2a94e3e6bb3a1d1bc205cb33b99cfe89551",
        "url": "https://github.com/tesseract-ocr/tessdata/raw/"
        "8e7c7ae5fa030ff24c36bd5c33be39fed1997efd/kan.traineddata",
        "license": "Apache-2.0",
        "label": "Tesseract, stock kan (tessdata, the default install)",
    },
    "kan_ft_ofl3": {
        "sha256": "a4fc2be41bda405b792dcdf50c9a9ec84a64f241e997a52dedf108d93ee5a922",
        "url": "https://github.com/openkannada/kannada-ocr/releases/download/v0.2.0/kan_ft_ofl3.traineddata",
        "license": "Apache-2.0",
        "label": "Tesseract, Open Kannada kan_ft_ofl3 (v0.2.0)",
    },
    "kan_ft_ofl4": {
        "sha256": "4b7610d43b65e152ae0d093f2303df7c22ca516bf1745c9816d42222c63bbf30",
        "url": "https://github.com/openkannada/kannada-ocr/releases/download/v0.3.0/kan_ft_ofl4.traineddata",
        "license": "Apache-2.0",
        "label": "Tesseract, Open Kannada kan_ft_ofl4 (v0.3.0 release candidate)",
    },
}
PAGE_MODES = (3, 4)
"""Mode 3 is Tesseract's default and finds columns. Mode 4 assumes 1 column of text, which
copes better with drop capitals and ornaments in old books."""


def version() -> str:
    """Tesseract's and Leptonica's versions, from `tesseract --version`."""
    out = subprocess.run(["tesseract", "--version"], capture_output=True, text=True, check=True).stdout
    return " ".join(out.split()[:3])


def check_model(tessdata: Path, lang: str) -> Path:
    path = tessdata / f"{lang}.traineddata"
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing; `kocr-bench models` fetches it")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != MODELS[lang]["sha256"]:
        raise ValueError(f"{path} has SHA-256 {digest}, expected {MODELS[lang]['sha256']}")
    return path


class Tesseract:
    def __init__(self, tessdata: Path, lang: str, page_mode: int) -> None:
        check_model(tessdata, lang)
        self.tessdata, self.lang, self.page_mode = tessdata, lang, page_mode
        self.details = {"tesseract": version()}

    def __call__(self, image: Path) -> str:
        result = subprocess.run(
            [
                *("tesseract", str(image), "stdout", "--tessdata-dir", str(self.tessdata)),
                *("-l", self.lang, "--oem", "1", "--psm", str(self.page_mode)),
            ],
            capture_output=True,
            text=True,
            env={**os.environ, "OMP_THREAD_LIMIT": "1"},
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(f"tesseract failed on {image}: {result.stderr.strip()}")
        return result.stdout.replace("\f", "").strip()


def systems(tessdata: Path) -> list[System]:
    out = []
    for lang, model in MODELS.items():
        for mode in PAGE_MODES:
            out.append(
                System(
                    key=f"tesseract-{lang}-psm{mode}",
                    label=f"{model['label']}, page mode {mode}",
                    kind="local",
                    license=model["license"],
                    details={"model": lang, "model_sha256": model["sha256"], "psm": str(mode)},
                    load=lambda lang=lang, mode=mode: Tesseract(tessdata, lang, mode),
                )
            )
    return out


def release_tag(url: str) -> str:
    """The tag in a GitHub release download URL: .../releases/download/<tag>/<file>."""
    return url.split("/releases/download/")[1].split("/")[0]


def fetch_models(tessdata: Path) -> None:
    """Downloads each model once and checks its SHA-256.

    While a release is a draft, its file needs `gh` with access to openkannada/kannada-ocr.
    """
    tessdata.mkdir(parents=True, exist_ok=True)
    for lang, model in MODELS.items():
        path = tessdata / f"{lang}.traineddata"
        if not path.exists():
            try:
                urllib.request.urlretrieve(model["url"], path)
            except urllib.error.HTTPError:
                subprocess.run(
                    [
                        "gh",
                        "release",
                        "download",
                        release_tag(model["url"]),
                        "--repo",
                        "openkannada/kannada-ocr",
                        "--pattern",
                        path.name,
                        "--dir",
                        str(tessdata),
                    ],
                    check=True,
                )
        check_model(tessdata, lang)
