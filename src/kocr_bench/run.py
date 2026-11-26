# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Runs 1 system over the gold set and appends its outputs to results/predictions/<system>.jsonl.

Pages already in that file are skipped, so a stopped run resumes where it stopped.
"""

from __future__ import annotations

import json
import platform
import time
from datetime import UTC, datetime
from pathlib import Path

from . import goldset
from .cli import DATA, GOLD, RESULTS, client
from .systems import registry


def predictions_path(results: Path, key: str) -> Path:
    return results / "predictions" / f"{key}.jsonl"


def load_predictions(results: Path, key: str, pages: list[dict]) -> dict[str, dict]:
    """The latest output for each gold page that was read from that page's current scan.

    An output from a scan with another SHA-256 is stale and left out, so it is run again."""
    path = predictions_path(results, key)
    if not path.exists():
        return {}
    scans = {p["id"]: p["image_sha256"] for p in pages}
    rows = {row["id"]: row for row in map(json.loads, path.open(encoding="utf-8"))}
    return {i: row for i, row in rows.items() if i in scans and row.get("image_sha256") == scans[i]}


def run(key: str, tessdata: Path, limit: int | None = None) -> None:
    system = registry(tessdata)[key]
    if system.load is None:
        raise SystemExit(f"{key} is not run here: {system.details.get('status', 'no runner')}")
    pages = goldset.load(GOLD)
    if limit:
        pages = pages[:limit]
    images = goldset.fetch(client(), pages, DATA / "images")
    done = load_predictions(RESULTS, key, pages)
    todo = [p for p in pages if p["id"] not in done]
    if not todo:
        return
    recognize = system.load()
    path = predictions_path(RESULTS, key)
    path.parent.mkdir(parents=True, exist_ok=True)
    meta_path = path.with_suffix(".meta.json")
    runs = json.loads(meta_path.read_text(encoding="utf-8")).get("runs", []) if meta_path.exists() else []
    runs.append(
        {
            "started": datetime.now(UTC).isoformat(timespec="seconds"),
            "pages": len(todo),
            "machine": f"{platform.system()} {platform.release()} {platform.machine()}",
            "python": platform.python_version(),
            **getattr(recognize, "details", {}),
        }
    )
    meta = {"system": key, "label": system.label, "license": system.license, **system.details, "runs": runs}
    meta_path.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    with path.open("a", encoding="utf-8") as f:
        for page in todo:
            start = time.monotonic()
            text = recognize(images[page["id"]])
            row = {
                "id": page["id"],
                "image_sha256": page["image_sha256"],
                "seconds": round(time.monotonic() - start, 2),
                "text": text,
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
