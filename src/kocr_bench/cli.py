# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The kocr-bench command."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import goldset
from .http import Client

DATA = Path("data")
GOLD = Path("gold")
RESULTS = Path("results")


def client() -> Client:
    return Client(cache_dir=DATA / "cache" / "http", log_path=DATA / "requests.jsonl")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="kocr-bench", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("collect", help="read Wikisource and fetch candidate pages and scans")
    p.add_argument("--pages-per-book", type=int, default=10)

    sub.add_parser("select", help="assign subsets and write gold/pages.jsonl")

    sub.add_parser("fetch", help="download the gold scans and check their SHA-256")

    p = sub.add_parser("models", help="fetch the pinned Tesseract models")
    p.add_argument("--tessdata", type=Path, default=DATA / "tessdata")

    p = sub.add_parser("run", help="run 1 system over the gold set; resumes")
    p.add_argument("system")
    p.add_argument("--tessdata", type=Path, default=DATA / "tessdata")
    p.add_argument("--limit", type=int)

    sub.add_parser("report", help="score every system and write results/")

    p = sub.add_parser("report-private", help="score 1 privately run system into results/private/")
    p.add_argument("system")

    p = sub.add_parser("robustness", help="rescore with `kannadi normalize` and compare rankings")
    p.add_argument("kannadi", type=Path, help="path to a kannadi binary with the normalize command")
    p.add_argument("--form", default="canonical", choices=["canonical", "legacy", "search"])

    p = sub.add_parser("overlap", help="share of gold text found in a training corpus (TSV, text last)")
    p.add_argument("corpus", type=Path)
    sub.add_parser("systems", help="list the systems")

    args = parser.parse_args(argv)
    if args.command == "collect":
        exclusions = goldset.Exclusions.load(GOLD / "exclusions.json")
        goldset.collect(client(), exclusions, DATA / "collected", args.pages_per_book)
    elif args.command == "select":
        chosen = goldset.select(DATA / "collected", GOLD, goldset.renderer(client(), DATA / "images"))
        for subset in ("modern", "old", "degraded"):
            print(subset, sum(r["subset"] == subset for r in chosen))
    elif args.command == "fetch":
        goldset.fetch(client(), goldset.load(GOLD), DATA / "images")
    elif args.command == "models":
        from .systems.tesseract import fetch_models

        missing = fetch_models(args.tessdata)
        if missing:
            print(f"not fetched, so their systems will fail: {', '.join(missing)}", file=sys.stderr)
    elif args.command == "run":
        from .run import run

        run(args.system, args.tessdata, args.limit)
    elif args.command == "report":
        from .report import report

        report(GOLD, RESULTS)
    elif args.command == "report-private":
        from .report import private_report

        print(json.dumps(private_report(GOLD, RESULTS, args.system)["subsets"], indent=1))
    elif args.command == "robustness":
        from .report import robustness

        robustness(GOLD, RESULTS, args.kannadi, args.form)
    elif args.command == "overlap":
        from .overlap import shared_share

        pages = goldset.load(GOLD)
        lines = (row.rstrip("\n").split("\t")[-1] for row in args.corpus.open(encoding="utf-8"))
        shares = shared_share({p["id"]: p["text"] for p in pages}, lines)
        summary = {
            "corpus": args.corpus.name,
            "pages": len(pages),
            "mean_share": sum(shares.values()) / len(shares),
            "pages_over_10_percent": sum(v > 0.1 for v in shares.values()),
            "per_page": {k: round(v, 4) for k, v in shares.items()},
        }
        out = RESULTS / "corpus-overlap.json"
        out.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
        print(summary["mean_share"], summary["pages_over_10_percent"])
    elif args.command == "systems":
        from .systems import registry

        for system in registry(DATA / "tessdata").values():
            print(f"{system.key:28} {system.kind:7} {system.label}")
