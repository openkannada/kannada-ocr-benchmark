# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Plain text from HTML: Wikisource page views and the block HTML some OCR models write."""

from __future__ import annotations

import re
from html.parser import HTMLParser


class TextParser(HTMLParser):
    """Visible text of an HTML fragment, 1 block element per line; counts tables and images."""

    BLOCK = frozenset({"p", "div", "br", "hr", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "center"})
    SKIP_CLASSES = ("reference", "mw-cite-backlink", "mw-editsection", "noprint")
    VOID = frozenset({"br", "hr", "img", "meta", "link", "input", "wbr", "col", "source"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.stack: list[tuple[str, bool]] = []
        self.tables = 0
        self.images = 0

    def _skipping(self) -> bool:
        return any(skip for _, skip in self.stack)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tables += tag == "table"
        self.images += tag == "img"
        if tag in self.BLOCK:
            self.parts.append("\n")
        if tag in self.VOID:
            return
        classes = dict(attrs).get("class") or ""
        style = (dict(attrs).get("style") or "").replace(" ", "")
        skip = (
            tag in ("style", "script")
            or any(c in classes.split() for c in self.SKIP_CLASSES)
            or "display:none" in style
        )
        self.stack.append((tag, skip))

    def handle_endtag(self, tag: str) -> None:
        if tag in self.VOID:
            return
        while self.stack:
            open_tag, _ = self.stack.pop()
            if open_tag == tag:
                break
        if tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skipping():
            self.parts.append(data.replace("\n", " "))

    def text(self) -> str:
        lines = (re.sub(r"[ \t\u00a0]+", " ", line).strip() for line in "".join(self.parts).split("\n"))
        return "\n".join(line for line in lines if line)


def html_text(fragment: str) -> str:
    parser = TextParser()
    parser.feed(fragment)
    parser.close()
    return parser.text()
