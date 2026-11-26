# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""IndicPhotoOCR, a scene-text toolkit from IIT Jodhpur: its TextBPN++ detector, then its Kannada
PARSeq recognizer on each box. It runs in its own environment; see scripts/indicphotoocr.sh."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from . import System
from .layout import Box, lines_from_boxes

ROOT = Path(__file__).resolve().parents[3]
PYTHON = ROOT / "data" / "venvs" / "indicphotoocr" / "bin" / "python"
WORKER = ROOT / "scripts" / "indicphotoocr_worker.py"
MARKER = "KOCR-BENCH"
COMMIT = "0f4c2714809358c94ea5d56e87949fb9f94c3cbc"
THREADS = "4"
"""Its CPU pipeline otherwise takes every core of a machine shared with other jobs."""


def parse_reply(line: str) -> str:
    boxes = json.loads(line.split("\t", 1)[1])
    return lines_from_boxes([Box(left, top, right, bottom, text) for left, top, right, bottom, text in boxes])


class IndicPhotoOCR:
    def __init__(self) -> None:
        if not PYTHON.exists():
            raise FileNotFoundError(f"{PYTHON} is missing; run scripts/indicphotoocr.sh")
        self.process = subprocess.Popen(
            [str(PYTHON), "-I", str(WORKER)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env={**os.environ, "OMP_NUM_THREADS": THREADS, "MKL_NUM_THREADS": THREADS},
        )
        self.details = {"threads": THREADS}

    def __call__(self, image: Path) -> str:
        assert self.process.stdin and self.process.stdout
        self.process.stdin.write(f"{image.resolve()}\n")
        self.process.stdin.flush()
        for line in self.process.stdout:
            if line.startswith(MARKER + "\t"):
                return parse_reply(line)
        raise RuntimeError(f"IndicPhotoOCR stopped while reading {image}")


SYSTEM = System(
    key="indicphotoocr",
    label="IndicPhotoOCR 1.3.1, TextBPN++ and the Kannada PARSeq recognizer",
    kind="local",
    license="MIT",
    details={"source": f"github.com/Bhashini-IITJ/IndicPhotoOCR@{COMMIT}", "device": "cpu"},
    load=IndicPhotoOCR,
)
