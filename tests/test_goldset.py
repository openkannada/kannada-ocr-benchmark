# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import json

import numpy as np
import pytest
from PIL import Image

from kocr_bench import goldset
from kocr_bench.goldset import DegradedRule, Exclusions, book_eligibility, page_problem, spread, subset_of
from kocr_bench.scan import measure
from kocr_bench.wikisource import Index, parse_page

NONE = Exclusions(books={}, pages=set())


def index(year: str = "1920", file: str = "Book.djvu") -> Index:
    return Index(title="ಪರಿವಿಡಿ:" + file, file=file, fields={"Year": year}, pages={1: 4})


def test_open_licenses_are_eligible():
    assert book_eligibility(index("1920"), ["PDM", "Public domain"], NONE) == ""
    assert book_eligibility(index("1990"), ["CC BY-SA 4.0"], NONE) == ""


def test_excluded_book_keeps_its_reason():
    exclusions = Exclusions(books={"Book.djvu": "trained on"}, pages=set())
    assert book_eligibility(index(), ["PDM"], exclusions) == "trained on"


def test_undated_book_is_not_used():
    assert "no year" in book_eligibility(index(""), ["PDM"], NONE)


def test_non_free_license_is_not_used():
    assert "not public domain" in book_eligibility(index(), ["CC BY-NC-SA 4.0"], NONE)


def test_public_domain_tag_on_a_modern_book_is_doubtful():
    assert "doubtful" in book_eligibility(index("1985"), ["PDM", "Public domain"], NONE)
    assert book_eligibility(index("1949"), ["PDM", "Public domain"], NONE) == ""


def test_spread_skips_front_matter_and_spaces_pages():
    picked = spread(list(range(1, 101)), 4)
    assert len(picked) == 4
    assert min(picked) > 5 and max(picked) <= 95
    assert spread([3, 4], 10) == [3, 4]


def test_page_problems():
    body = "ಕನ್ನಡ ಸಾಹಿತ್ಯ " * 40
    assert page_problem(body, tables=0) == ""
    assert page_problem(body, tables=1) == "has a table"
    assert page_problem("ಕನ್ನಡ", tables=0) == "under 400 characters"
    assert page_problem("English text only " * 30, tables=0) == "under 80% Kannada letters"
    assert page_problem(body + "ಕಚ್ಛವಾ೩ರವ ಗಳc", tables=0) == "reference looks unproofread"
    assert page_problem(body + "೧೮೭೨ನೆಯ ||೨|| ಹಿಂಗss ಬ೦ದರು", tables=0) == ""
    assert page_problem(body + "ఎల్లే", tables=0) == "reference has letters of another Indic script"
    assert page_problem(body + "அ", tables=0) == "reference has letters of another Indic script"
    assert page_problem(body + "ಗತಃ। ತಾ॥", tables=0) == ""
    for tag in ("ಸಾಲು<br/", "</poem>", "<\\p>", "{{gap}}", "&lt;pages"):
        assert page_problem(body + tag, tables=0) == "reference has wiki markup", tag
    assert page_problem(body + "ವರುಣ < ಹಂಸ", tables=0) == ""


def test_degraded_rule_and_subsets():
    rule = DegradedRule()
    clean = {"line_pitch": 40, "contrast": 200, "speckle": 0.05}
    assert rule.reasons(clean) == []
    assert rule.reasons({**clean, "line_pitch": 19}) == ["low resolution"]
    assert rule.reasons({**clean, "line_pitch": 20}) == []
    assert rule.reasons({**clean, "contrast": 120}) == ["faded or discolored"]
    assert rule.reasons({**clean, "contrast": 121}) == []
    assert rule.reasons({**clean, "speckle": 0.22}) == ["speckled or broken type"]
    assert subset_of(1920, []) == "old"
    assert subset_of(1950, []) == "modern"
    assert subset_of(1990, ["faded"]) == "degraded"


def test_scan_measures_line_pitch_and_contrast(tmp_path):
    page = np.full((600, 400), 230, dtype=np.uint8)
    for top in range(40, 560, 30):
        page[top : top + 12, 50:350] = 30
    path = tmp_path / "page.png"
    Image.fromarray(page).save(path)
    q = measure(path)
    assert q.line_pitch == 30
    assert q.contrast == 200
    assert q.speckle == 0
    page[100, 365] = 30
    page[300, 30] = 30
    Image.fromarray(page).save(path)
    assert measure(path).speckle > 0


PAGE_HTML = """<script>"wgRevisionId":4242,</script>
<div class="pagetext"><div><p>ಒಂದನೆಯ ಸಾಲು<br>ಎರಡನೆಯ <sup class="reference">[1]</sup>ಸಾಲು</p>
<span style="display: none">ಮರೆ</span></div></div>
<div class="prp-page-image"><span><img src="//thumb.wikimedia.org/x/page5-1280px-B.djvu.jpg?utm=1"
 decoding="async" width="1280" height="2000" data-file-width="2400" data-file-height="3750"></span></div>"""


def test_parse_page_reads_text_revision_and_scan():
    page = parse_page("ಪುಟ:B.djvu/೫", PAGE_HTML)
    assert page is not None
    assert page.text == "ಒಂದನೆಯ ಸಾಲು\nಎರಡನೆಯ ಸಾಲು"
    assert page.revision == 4242
    assert page.image_url == "https://thumb.wikimedia.org/x/page5-1280px-B.djvu.jpg"
    assert (page.image_width, page.file_width) == (1280, 2400)
    assert page.permalink.endswith("oldid=4242")


def test_select_caps_pages_per_book_and_subset(tmp_path):
    collected = tmp_path / "collected"
    collected.mkdir()
    books = [
        {"file": "Old.djvu", "year": 1910, "scan_licenses": ["PDM"], "license_page": "u"},
        {"file": "New.pdf", "year": 1990, "scan_licenses": ["CC BY-SA 4.0"], "license_page": "u"},
    ]
    (collected / "books.json").write_text(json.dumps(books))
    clean = {"line_pitch": 40, "contrast": 200, "speckle": 0.05}
    faded = {**clean, "contrast": 100}
    rows = []
    for file in ("Old.djvu", "New.pdf"):
        for n in range(1, 7):
            rows.append(
                {
                    "file": file,
                    "page": n,
                    "quality": 4,
                    "page_url": "p",
                    "permalink": "l",
                    "image_url": f"https://x/{file}/{n}.jpg",
                    "image_sha256": "0" * 64,
                    "image_width": 1280,
                    "image_height": 2000,
                    "scan_quality": faded if n == 6 else clean,
                    "problem": "has a table" if n == 1 else "",
                    "text": "ಕನ್ನಡ ಸಾಹಿತ್ಯ " * 40 + ("ಕಚ್ಛವಾ೩ರವ ಗಳc" if n == 2 else ""),
                }
            )
    (collected / "candidates.jsonl").write_text("\n".join(json.dumps(r) for r in rows))

    def render(url):
        return {"image_url": url + "?big", "image_sha256": "1" * 64, "image_width": 1280, "image_height": 9}

    chosen = goldset.select(
        collected, tmp_path / "gold", render, per_book={"old": 3, "modern": 3, "degraded": 3}
    )
    subsets = [(r["book"], r["subset"]) for r in chosen]
    assert subsets.count(("Old.djvu", "old")) == 3
    assert subsets.count(("New.pdf", "modern")) == 3
    assert subsets.count(("Old.djvu", "degraded")) == 1
    assert all(r["page"] not in (1, 2) for r in chosen)
    assert [r["id"] for r in chosen] == [goldset.page_id(r["book"], r["page"]) for r in chosen]
    assert len({r["id"] for r in chosen}) == len(chosen)
    assert len(goldset.load(tmp_path / "gold")) == len(chosen)
    first = chosen[0]
    assert first["image_url"] == first["view_url"] + "?big"
    assert (first["image_sha256"], first["view_sha256"]) == ("1" * 64, "0" * 64)


def test_the_systems_read_a_wider_render_of_the_page_view_thumbnail():
    from kocr_bench.goldset import render_url

    thumb = "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/B.pdf/page51-500px-B.pdf.jpg"
    assert render_url(thumb) == thumb.replace("-500px-", "-1280px-")
    assert render_url(thumb, 960).endswith("/page51-960px-B.pdf.jpg")
    with pytest.raises(ValueError):
        render_url("https://upload.wikimedia.org/wikipedia/commons/a/a9/B.jpg")


def test_each_image_url_has_its_own_file(tmp_path):
    from kocr_bench.goldset import image_path

    small = "https://x/page5-500px-B.pdf.jpg"
    assert image_path(tmp_path, small) != image_path(tmp_path, small.replace("500px", "1280px"))


def test_line_pitch_is_not_the_search_floor_on_pages_with_gaps():
    from kocr_bench.scan import line_pitch

    ink = np.zeros((1500, 400))
    y, i = 100, 0
    while y < 1300:
        for _ in range((1, 2, 3)[i % 3]):
            ink[y : y + 22, 60:340] = 1
            y += 49
        y += 49
        i += 1
    pitch = line_pitch(ink)
    assert pitch > DegradedRule().max_line_pitch
    assert pitch % 49 == 0


def test_spread_leaves_out_the_first_and_last_twentieth():
    assert spread(list(range(1, 101)), 100) == list(range(6, 96))


def test_each_unproofread_spelling_counts_on_its_own():
    from kocr_bench.goldset import reference_noise

    for word in ("ಕಚ್ಛವಾ೩ರವ", "೬೨ಾಗಿ", "ಗಳc", "qಕ"):
        assert reference_noise(word) == 1.0, word
    for word in ("೧೮೭೨ನೆಯ", "ಹೊಲೆಯ||೨||", "ಹಿಂಗss", "ಬ೦ದರು", "೧.ಬಸವಣ್ಣನವರ"):
        assert reference_noise(word) == 0.0, word
