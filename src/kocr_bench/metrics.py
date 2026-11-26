# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Character and word error rates, summed over pages, with book-level bootstrap intervals."""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from rapidfuzz.distance import Levenshtein

from .normalize import normalize


@dataclass(frozen=True)
class PageScore:
    page_id: str
    book: str
    char_errors: int
    chars: int
    word_errors: int
    words: int


def score_page(
    page_id: str, book: str, reference: str, hypothesis: str, prepare: Callable[[str], str] = normalize
) -> PageScore:
    ref, hyp = prepare(reference), prepare(hypothesis)
    ref_words, hyp_words = ref.split(), hyp.split()
    return PageScore(
        page_id=page_id,
        book=book,
        char_errors=Levenshtein.distance(ref, hyp),
        chars=len(ref),
        word_errors=Levenshtein.distance(ref_words, hyp_words),
        words=len(ref_words),
    )


def cer(scores: Sequence[PageScore]) -> float:
    return sum(s.char_errors for s in scores) / sum(s.chars for s in scores)


def wer(scores: Sequence[PageScore]) -> float:
    return sum(s.word_errors for s in scores) / sum(s.words for s in scores)


def _by_book(scores: Sequence[PageScore]) -> list[list[PageScore]]:
    books: dict[str, list[PageScore]] = {}
    for s in scores:
        books.setdefault(s.book, []).append(s)
    return [books[b] for b in sorted(books)]


def bootstrap(
    scores: Sequence[PageScore], metric=cer, rounds: int = 2000, seed: int = 0
) -> tuple[float, float]:
    """A 95% percentile interval, resampling whole books, since pages of 1 book share a typeface,
    a scan and a proofreader."""
    books = _by_book(scores)
    rng = random.Random(seed)
    samples = sorted(
        metric([s for book in rng.choices(books, k=len(books)) for s in book]) for _ in range(rounds)
    )
    return samples[int(0.025 * rounds)], samples[int(0.975 * rounds) - 1]


def paired_difference(
    a: Sequence[PageScore], b: Sequence[PageScore], metric=cer, rounds: int = 2000, seed: int = 0
) -> tuple[float, float, float]:
    """metric(a) - metric(b) on the same pages, with a 95% interval from the same book resamples."""
    b_by_page = {s.page_id: s for s in b}
    pairs = [(s, b_by_page[s.page_id]) for s in a if s.page_id in b_by_page]
    if len(pairs) != len(a) or len(pairs) != len(b):
        raise ValueError("paired scores must cover the same pages")
    books: dict[str, list[tuple[PageScore, PageScore]]] = {}
    for pair in pairs:
        books.setdefault(pair[0].book, []).append(pair)
    groups = [books[k] for k in sorted(books)]
    rng = random.Random(seed)

    def diff(sample: list[tuple[PageScore, PageScore]]) -> float:
        return metric([x for x, _ in sample]) - metric([y for _, y in sample])

    samples = sorted(diff([p for g in rng.choices(groups, k=len(groups)) for p in g]) for _ in range(rounds))
    return diff(pairs), samples[int(0.025 * rounds)], samples[int(0.975 * rounds) - 1]
