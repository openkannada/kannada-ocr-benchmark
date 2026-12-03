# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

from pathlib import Path

from kocr_bench.htmltext import html_text
from kocr_bench.systems import registry
from kocr_bench.systems.layout import Box, lines_from_boxes


def test_boxes_become_lines_in_reading_order():
    boxes = [
        Box(200, 102, 300, 120, "ಎರಡು"),
        Box(10, 100, 100, 118, "ಒಂದು"),
        Box(10, 150, 100, 168, "ಮೂರು"),
        Box(0, 0, 1, 1, " "),
    ]
    assert lines_from_boxes(boxes) == "ಒಂದು ಎರಡು\nಮೂರು"
    assert lines_from_boxes([]) == ""


def test_block_html_becomes_lines():
    assert html_text("<p>ಒಂದು<br/>ಎರಡು</p><p><b>ಮೂರು</b></p>") == "ಒಂದು\nಎರಡು\nಮೂರು"


def test_vendors_have_no_runner_until_approved():
    systems = registry(Path("data/tessdata"))
    vendors = [s for s in systems.values() if s.kind == "vendor"]
    assert {s.key for s in vendors} == {"gemini", "google-document-ai", "sarvam-vision"}
    assert all(s.load is None and s.details["status"].startswith("pending") for s in vendors)


def test_both_tesseract_models_and_page_modes_are_registered():
    keys = set(registry(Path("data/tessdata")))
    for model in ("kan", "kan_tessdata", "kan_ft_ofl3", "kan_ft_ofl4"):
        for mode in (3, 4):
            assert f"tesseract-{model}-psm{mode}" in keys


def test_draft_release_downloads_use_the_tag_in_the_model_url():
    from kocr_bench.systems.tesseract import MODELS, release_tag

    assert release_tag(MODELS["kan_ft_ofl3"]["url"]) == "v0.2.0"
    assert release_tag(MODELS["kan_ft_ofl4"]["url"]) == "v0.3.0"
    assert release_tag(MODELS["kan"]["url"]) is None


def _http_404(url, path):
    import urllib.error

    raise urllib.error.HTTPError(url, 404, "Not Found", None, None)


def test_an_unpublished_release_is_skipped_and_the_other_models_still_load(tmp_path, monkeypatch):
    import subprocess

    from kocr_bench.systems import tesseract

    monkeypatch.setattr(tesseract.urllib.request, "urlretrieve", _http_404)
    monkeypatch.setattr(
        tesseract.subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess(a, 1, "", "release not found"),
    )
    checked = []
    monkeypatch.setattr(tesseract, "check_model", lambda tessdata, lang: checked.append(lang))
    for lang in tesseract.MODELS:
        if lang != "kan_ft_ofl4":
            (tmp_path / f"{lang}.traineddata").write_bytes(b"model")
    assert tesseract.fetch_models(tmp_path) == ["kan_ft_ofl4"]
    assert "kan_ft_ofl4" not in checked and len(checked) == len(tesseract.MODELS) - 1


def test_a_missing_gh_counts_as_an_unpublished_release(tmp_path, monkeypatch):
    from kocr_bench.systems import tesseract

    def no_gh(*args, **kwargs):
        raise FileNotFoundError("gh")

    monkeypatch.setattr(tesseract.urllib.request, "urlretrieve", _http_404)
    monkeypatch.setattr(tesseract.subprocess, "run", no_gh)
    assert not tesseract.download(tesseract.MODELS["kan_ft_ofl4"]["url"], tmp_path / "m.traineddata")


def test_a_broken_transfer_leaves_no_file(tmp_path, monkeypatch):
    import urllib.error

    import pytest

    from kocr_bench.systems import tesseract

    def broken(url, path):
        Path(path).write_bytes(b"half")
        raise urllib.error.ContentTooShortError("short", None)

    monkeypatch.setattr(tesseract.urllib.request, "urlretrieve", broken)
    with pytest.raises(urllib.error.ContentTooShortError):
        tesseract.download(tesseract.MODELS["kan"]["url"], tmp_path / "kan.traineddata")
    assert list(tmp_path.iterdir()) == []


def test_a_failed_plain_download_keeps_its_http_error(tmp_path, monkeypatch):
    import urllib.error

    import pytest

    from kocr_bench.systems import tesseract

    monkeypatch.setattr(tesseract.urllib.request, "urlretrieve", _http_404)
    with pytest.raises(urllib.error.HTTPError):
        tesseract.download(tesseract.MODELS["kan"]["url"], tmp_path / "kan.traineddata")


def test_indicphotoocr_reply_becomes_lines():
    from kocr_bench.systems.indicphoto import parse_reply

    reply = 'KOCR-BENCH\t[[120, 10, 200, 30, "ಎರಡು"], [10, 12, 100, 30, "ಒಂದು"], [10, 60, 90, 80, "ಮೂರು"]]\n'
    assert parse_reply(reply) == "ಒಂದು ಎರಡು\nಮೂರು"


def test_dots_markup_is_stripped():
    from kocr_bench.systems.dots import strip_markup

    assert strip_markup("```text\nಕನ್ನಡ\n```<|endoftext|>") == "ಕನ್ನಡ"
    assert strip_markup("ಕನ್ನಡ<|im_end|>") == "ಕನ್ನಡ"


def test_lipignani_blocks_join_in_order():
    from kocr_bench.systems.lipignani import join_blocks

    assert join_blocks({10: "ಹತ್ತು\n", 2: "ಎರಡು", 1: " ಒಂದು"}) == "ಒಂದು\nಎರಡು\nಹತ್ತು"
