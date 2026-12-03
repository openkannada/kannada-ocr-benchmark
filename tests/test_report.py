# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import json
import stat

import pytest

from kocr_bench.kannadi import kannadi_normalizer
from kocr_bench.report import report, robustness

PAGES = [
    {
        "id": "0001",
        "subset": "old",
        "book": "A",
        "text": "ಕನ್ನಡ ನಾಡು ನುಡಿ",
        "image_sha256": "a",
        "image_width": 1280,
    },
    {
        "id": "0002",
        "subset": "modern",
        "book": "B",
        "text": "ಹೊಸ ಪುಸ್ತಕ ಇದು",
        "image_sha256": "b",
        "image_width": 800,
    },
    {
        "id": "0003",
        "subset": "degraded",
        "book": "C",
        "text": "ಹಳೆಯ ಕಾಗದ",
        "image_sha256": "c",
        "image_width": 900,
    },
]


def write(tmp_path, outputs: dict[str, list[str]]):
    gold = tmp_path / "gold"
    gold.mkdir()
    (gold / "pages.jsonl").write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in PAGES) + "\n")
    predictions = tmp_path / "results" / "predictions"
    predictions.mkdir(parents=True)
    for key, texts in outputs.items():
        rows = [
            {"id": p["id"], "image_sha256": p["image_sha256"], "seconds": 1.0, "text": t}
            for p, t in zip(PAGES, texts, strict=True)
        ]
        (predictions / f"{key}.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows))
    return gold, tmp_path / "results"


def test_report_scores_complete_runs_and_lists_the_rest(tmp_path):
    gold, results = write(
        tmp_path,
        {
            "tesseract-kan-psm3": ["ಕನ್ನಡ ನಾದು ನುಡಿ", "ಹೊಸ ಪುಸ್ತಕ ಇದು", "ಹಳೆಯ ಕಾಗದ"],
            "tesseract-kan_ft_ofl3-psm3": [p["text"] for p in PAGES],
        },
    )
    (results / "predictions" / "easyocr.jsonl").write_text(
        json.dumps({"id": "0001", "image_sha256": "a", "seconds": 1, "text": "ಕನ್ನಡ"}, ensure_ascii=False)
    )
    out = report(gold, results)
    stock = out["systems"]["tesseract-kan-psm3"]
    assert stock["status"] == "scored"
    assert stock["subsets"]["old"]["cer"] == pytest.approx(1 / 15)
    assert stock["subsets"]["modern"]["cer"] == 0
    assert out["systems"]["tesseract-kan_ft_ofl3-psm3"]["subsets"]["all"]["cer"] == 0
    assert out["systems"]["easyocr"]["status"].startswith("incomplete: 2 of 3")
    assert out["systems"]["gemini"]["status"].startswith("pending")
    diff = next(c for c in out["comparisons"] if c["subset"] == "old")
    assert diff["cer_difference"] == pytest.approx(-1 / 15)
    md = (results / "results.md").read_text()
    assert "Not scored" in md and "Azure" in md and "tesseract-training-kannada" in md
    assert md.index("kan_ft_ofl3") < md.index("stock kan")


def fake_kannadi(tmp_path, body: str):
    path = tmp_path / "kannadi"
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


def test_kannadi_normalizer_maps_each_text_through_1_call(tmp_path):
    binary = fake_kannadi(tmp_path, "tr 'ಕ' 'ಗ'")
    prepare = kannadi_normalizer(binary, ["ಕನ್ನಡ\nನಾಡು", "ಮನು-\nಷ್ಯ"])
    assert prepare("ಕನ್ನಡ\nನಾಡು") == "ಗನ್ನಡ ನಾಡು"
    assert prepare("ಮನು-\nಷ್ಯ") == "ಮನುಷ್ಯ"


def test_kannadi_normalizer_refuses_output_that_does_not_line_up(tmp_path):
    with pytest.raises(ValueError):
        kannadi_normalizer(fake_kannadi(tmp_path, "sed 's/ನಾಡು/ನಾ\\\nಡು/'"), ["ಕನ್ನಡ ನಾಡು", "ಹೊಸ"])
    split_and_unterminated = "sed 's/ನಾಡು/ನಾ\\\nಡು/' | perl -pe 'chomp if eof'"
    with pytest.raises(ValueError):
        kannadi_normalizer(fake_kannadi(tmp_path, split_and_unterminated), ["ಕನ್ನಡ ನಾಡು", "ಹೊಸ"])


def test_robustness_ranks_under_both_normalizations(tmp_path, monkeypatch):
    gold, results = write(
        tmp_path,
        {
            "tesseract-kan-psm3": ["ಕನ್ನಡ ನಾದು ನುಡಿ", "ಹೊಸ ಪುಸ್ತಕ ಇದು", "ಹಳೆಯ ಕಾಗದ"],
            "tesseract-kan_ft_ofl3-psm3": [p["text"] for p in PAGES],
        },
    )
    out = robustness(gold, results, fake_kannadi(tmp_path, "cat"))
    ft = out["systems"]["tesseract-kan_ft_ofl3-psm3"]["all"]
    assert ft["rank_cer"] == ft["rank_cer_kannadi"] == 1
    assert (results / "robustness-kannadi-canonical.json").exists()


def test_outputs_from_another_scan_are_stale(tmp_path):
    from kocr_bench.run import load_predictions

    gold, results = write(tmp_path, {"easyocr": [p["text"] for p in PAGES]})
    path = results / "predictions" / "easyocr.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    rows[1]["image_sha256"] = "old scan"
    rows.append({"id": "0003", "image_sha256": "c", "seconds": 1, "text": "ಹೊಸದು"})
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows))
    fresh = load_predictions(results, "easyocr", PAGES)
    assert set(fresh) == {"0001", "0003"}
    assert fresh["0003"]["text"] == "ಹೊಸದು"
    assert report(gold, results)["systems"]["easyocr"]["status"].startswith("incomplete: 1 of 3")


def test_private_systems_stay_out_of_the_public_tables(tmp_path):
    from kocr_bench.report import private_report

    texts = [p["text"] for p in PAGES]
    gold, results = write(tmp_path, {"lipignani": texts, "tesseract-kan_ft_ofl3-psm4": texts})
    out = report(gold, results)
    assert out["systems"]["lipignani"]["status"].startswith("run privately")
    assert "subsets" not in out["systems"]["lipignani"]
    private = private_report(gold, results, "lipignani")
    assert private["subsets"]["all"]["cer"] == 0
    assert private["cer_difference"]["all"][0] == 0
    assert (results / "private" / "lipignani.json").exists()
    assert "lipignani" not in robustness(gold, results, fake_kannadi(tmp_path, "cat"))["systems"]


def test_a_difference_that_rounds_to_zero_prints_without_a_sign():
    from kocr_bench.report import pct

    assert pct(-0.0004) == "0.0"
    assert pct(-0.0043) == "-0.4"
    assert pct(0.061) == "6.1"
