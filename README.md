# Kannada OCR benchmark

An independent benchmark of OCR for printed Kannada: modern print, pre-1950 print and degraded scans. Nobody else publishes independent numbers for Kannada print or old print.

- **Gold set:** 235 proofread pages from 48 books on [Kannada Wikisource](https://kn.wikisource.org), printed from 1848 to 2024. The text is under CC BY-SA 4.0, and every scan is public domain or CC BY-SA. Each page is pinned to a Wikisource revision and a scan SHA-256, and records its source and license. Every system reads the page rendered 1280 pixels wide.
- **Systems:** stock Tesseract, Open Kannada's Tesseract fine-tunes, EasyOCR, Surya, IndicPhotoOCR and dots.mocr, all run on 1 Mac. Gemini, Google Document AI and Sarvam Vision are paid services and wait on approval.
- **Scoring:** character and word error rates after 1 shared normalization, per subset, with 95% intervals from resampling whole books.

## Results

Character error rate (CER) and word error rate (WER) in percent, lower is better. Brackets give the 95% interval from resampling whole books. All systems ran on 1 Mac with Apple silicon.

| System | Modern | Old | Degraded | All | WER, all | Seconds per page |
|---|---|---|---|---|---|---|
| Surya 2.5, 8-bit (surya-ocr 0.24.0), full-page mode | 2.5 | 4.7 | 3.7 | 4.0 [3.3, 4.8] | 24.6 | 26.3 |
| dots.mocr, 8-bit MLX build | 3.5 | 5.8 | 4.4 | 4.9 [4.2, 5.7] | 25.7 | 78.4 |
| Tesseract, Open Kannada kan_ft_ofl4 (v0.3.0 release candidate), page mode 4 | 2.7 | 6.9 | 5.7 | 5.8 [4.8, 6.9] | 32.3 | 1.2 |
| Tesseract, Open Kannada kan_ft_ofl3 (v0.2.0), page mode 4 | 2.7 | 7.4 | 5.9 | 6.1 [5.0, 7.3] | 33.9 | 1.2 |
| Tesseract, Open Kannada kan_ft_ofl4 (v0.3.0 release candidate), page mode 3 | 2.8 | 8.4 | 8.6 | 7.5 [6.0, 9.4] | 35.1 | 1.2 |
| Tesseract, Open Kannada kan_ft_ofl3 (v0.2.0), page mode 3 | 2.8 | 8.8 | 8.9 | 7.8 [6.3, 9.8] | 36.7 | 1.2 |
| Tesseract, stock kan (tessdata_best), page mode 4 | 3.6 | 10.2 | 8.2 | 8.4 [6.9, 10.0] | 39.6 | 1.1 |
| Tesseract, stock kan (tessdata, the default install), page mode 4 | 3.7 | 10.4 | 8.3 | 8.5 [7.0, 10.2] | 39.9 | 0.7 |
| Tesseract, stock kan (tessdata_best), page mode 3 | 3.6 | 11.8 | 11.2 | 10.2 [8.3, 12.5] | 42.5 | 1.1 |
| Tesseract, stock kan (tessdata, the default install), page mode 3 | 3.7 | 12.0 | 11.2 | 10.3 [8.4, 12.6] | 42.8 | 0.7 |
| EasyOCR 1.7.2, Kannada and English | 6.4 | 17.7 | 12.2 | 13.7 [11.7, 16.1] | 67.9 | 2.8 |
| IndicPhotoOCR 1.3.1, TextBPN++ and the Kannada PARSeq recognizer | 9.7 | 16.1 | 12.9 | 13.8 [12.4, 15.3] | 76.5 | 13.2 |

Lipi Gnani is run privately and its scores are held until its developers have seen them. Gemini, Google Document AI and Sarvam Vision are pending approval.

Full tables, with word error rates and paired differences, are in [results/results.md](results/results.md). The write-up for the site is [docs/writeup.md](docs/writeup.md).

## Gold set

| Subset | Pages | Books | Printed | What it tests |
|---|---|---|---|---|
| modern | 37 | 7 | 1965 to 2024 | offset print |
| old | 118 | 33 | 1848 to 1948 | letterpress, old typefaces and spellings |
| degraded | 80 | 14 | 1868 to 2024 | gray or show-through paper, or broken type |

Books that `kannada-ocr` trained or tuned on are left out, so the benchmark does not favor our own model. Degraded pages are chosen by measuring the 1280-pixel page images, never by OCR output. [docs/data-card.md](docs/data-card.md) explains every choice and its limits, and `gold/books.json` lists every Wikisource book with proofread pages and why it is or is not used.

## Normalization

Every reference and every output goes through the same steps before scoring (`src/kocr_bench/normalize.py`, version `nfc-zw-anusvara-v1`):

1. Unicode NFC.
2. Zero-width characters removed: ZWNJ, ZWJ, ZWSP, word joiner, BOM, soft hyphen.
3. The Kannada digit ೦ or a Latin o right after a Kannada letter or sign becomes the anusvara ಂ. They look the same in print, and Wikisource proofreaders often type them. This is rule L1 of the kannadi normalization profile.
4. A hyphen at the end of a printed line joins the word across the break.
5. Whitespace collapsed.

The default here is this repository's own normalization, since the kannadi normalization profile ([openkannada/kannadi#50](https://github.com/openkannada/kannadi/pull/50)) has not been released yet. `kocr-bench robustness <kannadi> --form <form>` rescores every public system with `kannadi normalize` and compares the rankings; `results/robustness-kannadi-*.json` hold the results for the `canonical` and `legacy` forms.

## Metrics

- **CER**: Levenshtein distance over Unicode code points, divided by reference length.
- **WER**: the same over whitespace-separated words.

Both are summed over pages before dividing. Intervals are 95% percentile intervals from 2000 bootstrap resamples of whole books, since pages of 1 book share a typeface, a scan and a proofreader. Paired differences resample the same books for both systems.

Scores are page level, so they include reading order and Wikisource conventions such as joined hyphenation and drop capitals typed on their own line. These costs differ by system: a system with its own layout analysis reads 2-column pages in order, while EasyOCR and IndicPhotoOCR return word boxes that `systems/layout.py` joins into lines for 1 column only.

## Reproduce

```sh
uv sync --extra easyocr --extra surya --extra vlm
./scripts/indicphotoocr.sh               # IndicPhotoOCR's own environment
uv run kocr-bench fetch                   # the 235 page images, checked against their SHA-256
uv run kocr-bench models                  # the 4 Tesseract models, checked; one whose release is not out yet is skipped
./scripts/run-local.sh                    # every local system, 1 at a time, with time limits
uv run kocr-bench report                  # results/results.json and results/results.md
```

Rebuilding the gold set from Wikisource (`kocr-bench collect`, then `select`) reads about 1200 pages at 1 request per second. Wikisource pages can change after the build, so a rebuild may differ; the committed `gold/pages.jsonl` is the benchmark. Surya needs `llama-server` (`brew install llama.cpp`). IndicPhotoOCR pins old versions of torch and numpy, so it runs in its own environment; see `scripts/indicphotoocr.sh`.

## Paid services

Gemini, Google Document AI and Sarvam Vision are listed in `src/kocr_bench/systems/vendors.py` as pending. They run only after spending is approved and keys are supplied. Some services do not read Kannada at all, and the results record that as a fact with its source:

- Azure AI Document Intelligence (Read) lists no Kannada for printed text.
- Apple's Vision framework on macOS 27 lists Hindi and Marathi but not Kannada.

## Related

- [kannada-ocr](https://github.com/openkannada/kannada-ocr): the fine-tuned Tesseract models `kan_ft_ofl3` and `kan_ft_ofl4` scored here, with their own training benchmark.
- [kannadi](https://github.com/openkannada/kannadi): the Kannada normalization profile used in the robustness check.
- [openkannada.org/ocr](https://openkannada.org/ocr/): the OCR page on the site.

## License

Code: [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option. Copyright 2026 The Open Kannada Authors.

- `gold/pages.jsonl`, `gold/books.json` and `results/predictions/`: CC BY-SA 4.0, since they hold or reproduce Kannada Wikisource text.
- Everything else written here, including `results/results.json`, `results/results.md` and `gold/exclusions.json`: CC BY 4.0.
- The scans are not stored here. Each keeps its own license, recorded per page.

[DATA-LICENSE.md](DATA-LICENSE.md) has the details, [NOTICE.md](NOTICE.md) the credits, and [LICENSES/](LICENSES) the full license texts; [REUSE.toml](REUSE.toml) covers every file. Contributions are welcome under the [DCO](CONTRIBUTING.md). The name Open Kannada is covered by [TRADEMARKS.md](TRADEMARKS.md).

Part of [Open Kannada](https://github.com/openkannada), free and open-source tools that make Kannada work properly on computers. Open Kannada is supported by [DataRavel Inc. (dba Luminik)](https://www.luminik.io).
