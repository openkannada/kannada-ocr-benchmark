# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Proofread Kannada Wikisource pages, their revisions and their scans.

Only `/wiki/` paths are fetched: the Wikimedia robots.txt disallows `/w/` (which holds api.php)
for general crawlers.
"""

from __future__ import annotations

import html
import re
import urllib.parse
from dataclasses import dataclass

from .htmltext import TextParser
from .http import Client

SITE = "https://kn.wikisource.org"
INDEX_NS = "ಪರಿವಿಡಿ:"
PAGE_NS = "ಪುಟ:"
INDEX_CATEGORIES = (
    "Category:Index_Validated",
    "Category:Index_Proofread",
    "Category:Index_Not-Proofread",
    "Category:Index_-_File_to_check",
    "Category:Index_-_Text_Layer_Requested",
)
KANNADA_DIGITS = "೦೧೨೩೪೫೬೭೮೯"


def wiki_url(title: str, query: str = "") -> str:
    return f"{SITE}/wiki/{urllib.parse.quote(title.replace(' ', '_'))}{query}"


def commons_url(file: str) -> str:
    return "https://commons.wikimedia.org/wiki/" + urllib.parse.quote("File:" + file.replace(" ", "_"))


def kannada_number(n: int) -> str:
    return "".join(KANNADA_DIGITS[int(d)] for d in str(n))


def parse_number(text: str) -> int | None:
    digits = "".join(str(KANNADA_DIGITS.index(c)) if c in KANNADA_DIGITS else c for c in text)
    return int(digits) if digits.isdigit() else None


def _strip_tags(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


@dataclass(frozen=True)
class Index:
    title: str
    file: str
    fields: dict[str, str]
    pages: dict[int, int]
    """Page number to proofread quality: 0 without text, 1 not proofread, 2 problematic,
    3 proofread, 4 validated."""

    @property
    def year(self) -> int | None:
        m = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", self.fields.get("Year", ""))
        return int(m.group(1)) if m else None

    @property
    def url(self) -> str:
        return wiki_url(self.title)


def list_indexes(client: Client, categories: tuple[str, ...] = INDEX_CATEGORIES) -> list[str]:
    """Every index page in the given categories, following "next page" links."""
    titles: set[str] = set()
    for category in categories:
        url: str | None = wiki_url(category)
        while url:
            body = client.get_text(url)
            for href in re.findall(r'href="/wiki/([^"#?]+)"', body):
                title = urllib.parse.unquote(href).replace("_", " ")
                if title.startswith(INDEX_NS):
                    titles.add(title)
            m = re.search(r'href="[^"]*[?&]amp;pagefrom=([^"&]+)[^"]*"[^>]*>ಮುಂದಿನ ಪುಟ', body)
            url = wiki_url(category, "?pagefrom=" + m.group(1)) if m else None
    return sorted(titles)


def read_index(client: Client, title: str) -> Index:
    body = client.get_text(wiki_url(title))
    fields = {
        _strip_tags(label): _strip_tags(value)
        for label, value in re.findall(
            r'class="ws-index-label"[^>]*>(.*?)</t[dh]>\s*<t[dh][^>]*class="ws-index-value"[^>]*>(.*?)</t[dh]>',
            body,
            re.S,
        )
    }
    file = title.removeprefix(INDEX_NS)
    page_prefix = f"{PAGE_NS}{file}/".replace(" ", "_")
    pages: dict[int, int] = {}
    for href, quality in re.findall(r'<a href="/wiki/([^"?#]+)"[^>]*class="[^"]*prp-pagequality-(\d)', body):
        href = urllib.parse.unquote(href)
        if href.startswith(page_prefix):
            number = parse_number(href[len(page_prefix) :])
            if number is not None:
                pages[number] = int(quality)
    return Index(title=title, file=file, fields=fields, pages=pages)


def file_licenses(client: Client, file: str) -> tuple[list[str], str]:
    """Short license names from the file's description page, and that page's URL.

    Commons first, then the local file page on Wikisource.
    """
    for url in (commons_url(file), wiki_url("ಚಿತ್ರ:" + file)):
        try:
            body = client.get_text(url)
        except Exception:
            continue
        names = re.findall(r'<span class="licensetpl_short"[^>]*>(.*?)</span>', body, re.S)
        if names:
            return sorted({_strip_tags(n) for n in names}), url
    return [], ""


@dataclass(frozen=True)
class Page:
    title: str
    revision: int
    text: str
    image_url: str
    image_width: int
    image_height: int
    file_width: int
    file_height: int
    tables: int
    images: int

    @property
    def url(self) -> str:
        return wiki_url(self.title)

    @property
    def permalink(self) -> str:
        return f"{SITE}/w/index.php?oldid={self.revision}"


def parse_page(title: str, body: str) -> Page | None:
    """The proofread text, revision and scan of a rendered Page view, or None if it has neither."""
    start = body.find('class="pagetext"')
    end = body.find('class="prp-page-image"')
    image = re.search(
        r'class="prp-page-image"><span><img src="([^"]+)"[^>]*?width="(\d+)" height="(\d+)"'
        r' data-file-width="(\d+)" data-file-height="(\d+)"',
        body,
    )
    revision = re.search(r'"wgRevisionId":(\d+)', body)
    if start < 0 or not image or not revision:
        return None
    parser = TextParser()
    parser.feed(body[body.rfind("<", 0, start) : end if end > start else None])
    text = parser.text()
    url = html.unescape(image.group(1)).split("?", 1)[0]
    return Page(
        title=title,
        revision=int(revision.group(1)),
        text=text,
        image_url="https:" + url if url.startswith("//") else url,
        image_width=int(image.group(2)),
        image_height=int(image.group(3)),
        file_width=int(image.group(4)),
        file_height=int(image.group(5)),
        tables=parser.tables,
        images=parser.images,
    )


def read_page(client: Client, index: Index, number: int) -> Page | None:
    title = f"{PAGE_NS}{index.file}/{kannada_number(number)}"
    return parse_page(title, client.get_text(wiki_url(title)))
