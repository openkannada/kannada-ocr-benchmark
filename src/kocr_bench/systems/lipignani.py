# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Lipi Gnani, the MILE lab's Kannada OCR (IISc), in a local Docker container with no network.

Its code has no license, so it is built by scripts/lipignani.sh under data/ and never committed,
and its scores stay private until MILE has seen them.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from . import System

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "data" / "lipignani-work"
IMAGE = "kocr-bench-lipignani"
COMMIT = "9cc56cb69110ebfe840c1e29c91bd4e3a0d57ab5"


def docker(*args: str) -> str:
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=True).stdout


def join_blocks(outputs: dict[int, str]) -> str:
    """The text of each output_<n>.txt, in block order."""
    return "\n".join(outputs[n].strip() for n in sorted(outputs))


class LipiGnani:
    def __init__(self) -> None:
        WORK.mkdir(parents=True, exist_ok=True)
        docker("rm", "-f", IMAGE)
        docker(
            "run", "-d", "--name", IMAGE, "--platform", "linux/amd64", "--network", "none",
            "-v", f"{WORK}:/work", "--entrypoint", "sleep", IMAGE, "infinity",
        )  # fmt: skip
        self.details = {"engine_commit": COMMIT, "network": "none"}

    def __call__(self, image: Path) -> str:
        name = image.name
        shutil.copy(image, WORK / name)
        script = (
            "cd /home/ocr && export LD_LIBRARY_PATH=$PWD/tensorflow-dev/lib:${LD_LIBRARY_PATH:-} && "
            f"rm -rf output/{name} && ./KannadaClassifier.exe -img /work/{name} > /dev/null 2>&1; "
            f'for f in output/{name}/output_*.txt; do [ -e "$f" ] && echo "@@@ $f" && cat "$f"; done'
        )
        out = docker("exec", IMAGE, "sh", "-c", script)
        (WORK / name).unlink()
        outputs: dict[int, str] = {}
        for chunk in out.split("@@@ ")[1:]:
            header, _, body = chunk.partition("\n")
            number = int(header.rsplit("output_", 1)[1].removesuffix(".txt"))
            outputs[number] = body
        return join_blocks(outputs)


SYSTEM = System(
    key="lipignani",
    label="Lipi Gnani (MILE lab, IISc), private run",
    kind="local",
    license="none stated",
    details={"source": f"github.com/MILE-IISc/MILE-OCR-Engine@{COMMIT}", "private": "true"},
    load=LipiGnani,
)
