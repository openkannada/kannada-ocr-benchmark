# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""The gold set: proofread Kannada Wikisource pages with openly licensed scans.

Building it has 2 steps. `collect` reads every index, keeps eligible books and fetches up to a
fixed number of proofread pages from each, with their scans. `select` assigns each page to 1
subset, downloads each chosen page rendered `RENDER_WIDTH` pixels wide and writes
`gold/pages.jsonl`. `fetch` downloads the renders listed there and checks them.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from .http import Client
from .normalize import normalize
from .scan import measure
from .wikisource import Index, file_licenses, list_indexes, read_index, read_page

OPEN_LICENSES = re.compile(r"^(PDM|Public domain|CC0|CC BY(-SA)? [0-9.]+)$")
PUBLIC_DOMAIN = re.compile(r"^(PDM|Public domain|CC0)$")
MODERN_FROM = 1950
"""Books printed in 1950 or later are modern print; earlier ones are old print."""
TEXT_LICENSE = "CC BY-SA 4.0"
RENDER_WIDTH = 1280
"""Every system reads each page rendered this wide. The page view shows narrower thumbnails, 500
pixels wide for most modern books, and the scan measures are taken on those."""
THUMB_WIDTH = re.compile(r"(/page\d+-)\d+(px-)")


@dataclass(frozen=True)
class Exclusions:
    books: dict[str, str]
    pages: set[tuple[str, int]]

    @classmethod
    def load(cls, path: Path) -> Exclusions:
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            books={b["file"]: b["reason"] for b in data["books"]},
            pages={(p["file"], p["page"]) for p in data["pages"]},
        )


def kannada_share(text: str) -> float:
    letters = [c for c in text if unicodedata.category(c)[0] in "LM"]
    if not letters:
        return 0.0
    return sum("ಀ" <= c <= "೿" for c in letters) / len(letters)


def book_eligibility(index: Index, licenses: list[str], exclusions: Exclusions) -> str:
    """Why a book cannot be used, or "" if it can."""
    if index.file in exclusions.books:
        return exclusions.books[index.file]
    if index.year is None:
        return "no year on its index page, so its subset is unknown"
    if not licenses:
        return "no license found for the scan"
    if not all(OPEN_LICENSES.match(name) for name in licenses):
        return "scan license is not public domain, CC0, CC BY or CC BY-SA: " + ", ".join(licenses)
    if index.year >= MODERN_FROM and all(PUBLIC_DOMAIN.match(name) for name in licenses):
        return f"tagged public domain on Commons but printed in {index.year}, so the tag is doubtful"
    return ""


def spread(numbers: list[int], count: int) -> list[int]:
    """Up to `count` numbers spread evenly, skipping the first and last 5% (covers, front matter)."""
    numbers = sorted(numbers)
    margin = len(numbers) // 20
    body = numbers[margin : len(numbers) - margin] or numbers
    if len(body) <= count:
        return body
    step = len(body) / count
    return [body[int(i * step + step / 2)] for i in range(count)]


KANNADA_LETTER = re.compile(r"[\u0c85-\u0cb9\u0cde\u0ce0\u0ce1]")
UNPROOFREAD = re.compile(
    r"[\u0c80-\u0ce5][\u0ce6-\u0cef]+[\u0c80-\u0ce5]"
    r"|[\u0ce6-\u0cef][\u0cbe-\u0ccd\u0cd5\u0cd6]"
    r"|[A-Za-rt-z][\u0c80-\u0cef]|[\u0c80-\u0cef][A-Za-rt-z]"
    r"|\ufffd"
)
"""Spellings that correct Kannada never has: a digit inside a word, a digit before a vowel sign,
or a Latin letter touching Kannada. Latin s is allowed, since proofreaders type it for the
avagraha. Raw OCR left in a page shows up as these."""


OTHER_INDIC = re.compile(r"[\u0900-\u0963\u0966-\u0c7f\u0d00-\u0dff]")
"""Letters of Indic scripts other than Kannada, left by the OCR that seeded a page. The
Devanagari dandas (U+0964, U+0965) are allowed, since Kannada text uses them."""
MARKUP = re.compile(r"<\\?/?[A-Za-z]|\{\{|\}\}|&lt;|&gt;")
"""Wiki or HTML tags typed into the text, such as <br/ or </poem>. A bare < is allowed, since
some books print it."""


def reference_noise(text: str) -> float:
    """Share of Kannada words in the reference with an unproofread spelling."""
    words = [w for w in normalize(text).split() if KANNADA_LETTER.search(w)]
    return sum(bool(UNPROOFREAD.search(w)) for w in words) / len(words) if words else 0.0


def page_problem(text: str, tables: int) -> str:
    """Why a page is not body text the benchmark can score, or "" if it is. Only the reference
    text and markup are read, never OCR output."""
    if tables:
        return "has a table"
    if len(normalize(text)) < 400:
        return "under 400 characters"
    if kannada_share(text) < 0.8:
        return "under 80% Kannada letters"
    if reference_noise(text) > 0.01:
        return "reference looks unproofread"
    if OTHER_INDIC.search(text):
        return "reference has letters of another Indic script"
    if MARKUP.search(text):
        return "reference has wiki markup"
    return ""


def page_id(file: str, page: int) -> str:
    """A short id that stays the same when other pages join or leave the set."""
    return hashlib.sha256(f"{file}/{page}".encode()).hexdigest()[:12]


def collect(client: Client, exclusions: Exclusions, out: Path, pages_per_book: int) -> None:
    """Writes `books.json` (every index with a verdict) and `candidates.jsonl` under `out`."""
    out.mkdir(parents=True, exist_ok=True)
    images = out / "images"
    books, candidates = [], []
    for title in list_indexes(client):
        index = read_index(client, title)
        proofread = [n for n, q in index.pages.items() if q >= 3]
        if not proofread:
            continue
        licenses, license_page = file_licenses(client, index.file)
        verdict = book_eligibility(index, licenses, exclusions)
        book = {
            "file": index.file,
            "index": index.url,
            "license_page": license_page,
            "title": index.fields.get("Title", ""),
            "author": index.fields.get("Author", ""),
            "publisher": index.fields.get("Publisher", ""),
            "year": index.year,
            "scan_licenses": licenses,
            "validated_pages": sum(q == 4 for q in index.pages.values()),
            "proofread_pages": sum(q == 3 for q in index.pages.values()),
            "excluded": verdict,
        }
        books.append(book)
        if verdict:
            continue
        validated = [n for n in proofread if index.pages[n] == 4]
        pool = [n for n in (validated or proofread) if (index.file, n) not in exclusions.pages]
        for number in spread(pool, pages_per_book):
            page = read_page(client, index, number)
            if page is None:
                continue
            problem = page_problem(page.text, page.tables)
            row = {
                "file": index.file,
                "page": number,
                "quality": index.pages[number],
                "page_url": page.url,
                "revision": page.revision,
                "permalink": page.permalink,
                "image_url": page.image_url,
                "image_width": page.image_width,
                "image_height": page.image_height,
                "scan_width": page.file_width,
                "scan_height": page.file_height,
                "problem": problem,
                "text": page.text,
            }
            if not problem:
                path = client.download(page.image_url, image_path(images, page.image_url))
                row["image_sha256"] = sha256(path)
                row["scan_quality"] = measure(path).as_dict()
            candidates.append(row)
    (out / "books.json").write_text(json.dumps(books, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (out / "candidates.jsonl").open("w", encoding="utf-8") as f:
        for row in candidates:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def image_path(images: Path, url: str) -> Path:
    suffix = Path(url).suffix or ".jpg"
    return images / f"{hashlib.sha256(url.encode()).hexdigest()[:16]}{suffix}"


def render_url(thumb_url: str, width: int = RENDER_WIDTH) -> str:
    """The same Wikimedia page thumbnail at another width."""
    url, n = THUMB_WIDTH.subn(rf"\g<1>{width}\g<2>", thumb_url)
    if n != 1:
        raise ValueError(f"not a Wikimedia page thumbnail: {thumb_url}")
    return url


Render = Callable[[str], dict]
"""Maps a page-view thumbnail URL to the `image_*` fields of the image the systems read."""


def renderer(client: Client, images: Path, width: int = RENDER_WIDTH) -> Render:
    def render(thumb_url: str) -> dict:
        url = render_url(thumb_url, width)
        path = client.download(url, image_path(images, url))
        with Image.open(path) as image:
            w, h = image.size
        return {"image_url": url, "image_sha256": sha256(path), "image_width": w, "image_height": h}

    return render


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass(frozen=True)
class DegradedRule:
    """A page is degraded when any 1 measure is past its limit. The limits were set by looking at
    the scans on both sides of each one."""

    max_line_pitch: float = 19.0
    max_contrast: float = 120.0
    min_speckle: float = 0.22

    def reasons(self, quality: dict[str, float]) -> list[str]:
        out = []
        if quality["line_pitch"] <= self.max_line_pitch:
            out.append("low resolution")
        if quality["contrast"] <= self.max_contrast:
            out.append("faded or discolored")
        if quality["speckle"] >= self.min_speckle:
            out.append("speckled or broken type")
        return out


def subset_of(year: int, reasons: list[str]) -> str:
    if reasons:
        return "degraded"
    return "modern" if year >= MODERN_FROM else "old"


PER_BOOK = {"modern": 8, "old": 4, "degraded": 8}
"""Most pages per book in each subset. Old print has 3 times as many books as modern print, so it
takes fewer pages from each."""


def select(
    collected: Path,
    gold: Path,
    render: Render,
    per_book: dict[str, int] = PER_BOOK,
    rule: DegradedRule = DegradedRule(),
) -> list[dict]:
    """Assigns subsets and writes `gold/pages.jsonl` and `gold/books.json`, up to `per_book[subset]`
    pages per book in each subset, spread through the book. Subsets come from the page-view
    thumbnail; the systems read `render(thumbnail URL)`."""
    books = {b["file"]: b for b in json.loads((collected / "books.json").read_text(encoding="utf-8"))}
    rows = [json.loads(line) for line in (collected / "candidates.jsonl").open(encoding="utf-8")]
    groups: dict[tuple[str, str], dict[int, dict]] = {}
    for row in rows:
        if not (row["problem"] or page_problem(row["text"], tables=0)):
            subset = subset_of(books[row["file"]]["year"], rule.reasons(row["scan_quality"]))
            groups.setdefault((row["file"], subset), {})[row["page"]] = row
    picked = [
        (subset, group[n])
        for (_, subset), group in sorted(groups.items())
        for n in spread(list(group), per_book[subset])
    ]
    chosen: list[dict] = []
    for subset, row in sorted(picked, key=lambda p: (p[1]["file"], p[1]["page"])):
        book = books[row["file"]]
        reasons = rule.reasons(row["scan_quality"])
        chosen.append(
            {
                "id": page_id(row["file"], row["page"]),
                "subset": subset,
                "degraded_by": reasons,
                "book": row["file"],
                "year": book["year"],
                "page": row["page"],
                "quality": "validated" if row["quality"] == 4 else "proofread",
                "page_url": row["page_url"],
                "permalink": row["permalink"],
                "text_license": TEXT_LICENSE,
                "scan_license": ", ".join(book["scan_licenses"]),
                "scan_license_page": book["license_page"],
                **render(row["image_url"]),
                "view_url": row["image_url"],
                "view_sha256": row["image_sha256"],
                "scan_quality": row["scan_quality"],
                "text": row["text"],
            }
        )
    gold.mkdir(parents=True, exist_ok=True)
    with (gold / "pages.jsonl").open("w", encoding="utf-8") as f:
        for row in chosen:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    used = {r["book"] for r in chosen}
    listed = [{**b, "used": b["file"] in used} for b in books.values()]
    (gold / "books.json").write_text(
        json.dumps(listed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    return chosen


def load(gold: Path) -> list[dict]:
    return [json.loads(line) for line in (gold / "pages.jsonl").open(encoding="utf-8")]


def fetch(client: Client, pages: list[dict], images: Path) -> dict[str, Path]:
    """Downloads every image the systems read once and checks it against its SHA-256."""
    paths = {}
    for row in pages:
        path = client.download(row["image_url"], image_path(images, row["image_url"]))
        if sha256(path) != row["image_sha256"]:
            raise ValueError(f"{path} does not match the SHA-256 recorded for page {row['id']}")
        paths[row["id"]] = path
    return paths
