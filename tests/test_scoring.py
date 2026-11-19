# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

import pytest

from kocr_bench.metrics import PageScore, bootstrap, cer, paired_difference, score_page, wer
from kocr_bench.normalize import normalize


def test_nfc_joins_two_part_vowel_signs():
    assert normalize("ಕಿ\u0cd5ರ್ತಿ") == normalize("ಕೀರ್ತಿ")


def test_zero_width_joiners_are_ignored():
    assert normalize("ಕನ್\u200cನಡ") == "ಕನ್ನಡ"
    assert normalize("ರ್\u200dಕ") == "ರ್ಕ"


def test_whitespace_is_collapsed():
    assert normalize("  ಒಂದು\n\nಎರಡು\tಮೂರು ") == "ಒಂದು ಎರಡು ಮೂರು"


def test_line_end_hyphen_joins_the_word():
    assert normalize("ಮನು-\nಷ್ಯನು ಬಂದ") == "ಮನುಷ್ಯನು ಬಂದ"


def test_a_spaced_dash_at_line_end_is_kept():
    assert normalize("ಅವನು -\nಬಂದ") == "ಅವನು - ಬಂದ"


def test_digits_and_old_letters_are_not_folded():
    assert normalize("೧೨") != normalize("12")
    assert normalize("ಬಾೞ್") == "ಬಾೞ್"


def test_page_score_counts_characters_and_words():
    s = score_page("1", "b", "ಕನ್ನಡ ನಾಡು", "ಕನ್ನಡ ನಾದು")
    assert (s.char_errors, s.chars, s.word_errors, s.words) == (1, 10, 1, 2)


def test_rates_are_summed_over_pages_before_dividing():
    scores = [PageScore("1", "a", 1, 10, 1, 2), PageScore("2", "b", 9, 90, 0, 18)]
    assert cer(scores) == pytest.approx(0.1)
    assert wer(scores) == pytest.approx(0.05)


def books(errors_by_book: dict[str, list[int]]) -> list[PageScore]:
    return [
        PageScore(f"{book}{i}", book, e, 100, e, 20)
        for book, errors in errors_by_book.items()
        for i, e in enumerate(errors)
    ]


def test_bootstrap_resamples_books_not_pages():
    # 2 books, each uniform inside: book resampling can only give 1%, 5.5% or 10%.
    scores = books({"a": [1] * 50, "b": [10] * 50})
    low, high = bootstrap(scores, rounds=400)
    assert low == pytest.approx(0.01)
    assert high == pytest.approx(0.10)


def test_bootstrap_is_reproducible():
    scores = books({"a": [1, 2], "b": [5, 6], "c": [0, 9]})
    assert bootstrap(scores) == bootstrap(scores)


def test_paired_difference_on_the_same_pages():
    a = books({"a": [1, 1], "b": [2, 2]})
    b = books({"a": [3, 3], "b": [4, 4]})
    diff, low, high = paired_difference(a, b, rounds=200)
    assert diff == pytest.approx(-0.02)
    assert low == pytest.approx(-0.02)
    assert high == pytest.approx(-0.02)


def test_paired_difference_needs_the_same_pages():
    with pytest.raises(ValueError):
        paired_difference(books({"a": [1, 2]}), books({"a": [1]}))


def test_shared_windows_with_a_corpus():
    from kocr_bench.overlap import shared_share, windows

    page = "ಅದೆಷ್ಟೋ ಕಾಲದ ಮಾತು ಒಂದು ದಿನ ಸಂಜೆಯ ಹೊತ್ತಿನಲ್ಲಿ"
    assert len(windows("ಅ" * 25)) == 1
    shares = shared_share({"p": page, "q": "ಬೇರೆ ಪಠ್ಯ ಇಲ್ಲಿ ಏನೂ ಹಂಚಿಕೊಂಡಿಲ್ಲ ಬಿಡಿ"}, [page])
    assert shares["p"] == 1.0
    assert shares["q"] == 0.0


def test_zero_or_latin_o_after_a_letter_is_the_anusvara():
    assert normalize("ಬ೦ದರು") == "ಬಂದರು"
    assert normalize("ಚoಡಿಯ") == "ಚಂಡಿಯ"
    assert normalize("೧೦೦ ಪುಟ") == "೧೦೦ ಪುಟ"
    assert normalize("ಕನ್ನಡ ೦") == "ಕನ್ನಡ ೦"
    assert normalize("ಹಿಂಗss ok") == "ಹಿಂಗss ok"
    assert normalize("ಸo") == "ಸಂ"
