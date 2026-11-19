# Working on kannada-ocr-benchmark

Instructions for anyone changing this repository, human or AI agent.

## What this is

An independent benchmark of Kannada OCR. The gold set is proofread pages from Kannada Wikisource, in 3 subsets: modern print, pre-1950 print and degraded scans. Every OCR system reads the same scans, and every output is scored with the same normalization, character and word error rates, and book-level bootstrap intervals.

## Commands

```sh
uv sync                                  # add --extra easyocr --extra surya --extra vlm for those systems
uv run pytest                            # offline tests, under 5 seconds
uv run ruff check . && uv run ruff format --check .
uvx reuse lint                           # every file has a license

uv run kocr-bench collect                # read Wikisource, fetch candidate pages and scans (about 30 minutes)
uv run kocr-bench select                 # assign subsets, write gold/pages.jsonl and gold/books.json
uv run kocr-bench fetch                  # download the gold scans and check their SHA-256
uv run kocr-bench models                 # fetch the pinned Tesseract models
uv run kocr-bench systems                # list the systems
uv run kocr-bench run <system>           # resumable; writes results/predictions/<system>.jsonl
uv run kocr-bench report                 # writes results/results.json and results/results.md
./scripts/run-local.sh                   # every local system in turn, under time limits
```

Surya needs `llama-server` from llama.cpp (`brew install llama.cpp`). IndicPhotoOCR pins torch 2.5.0 and numpy 1.26, so `scripts/indicphotoocr.sh` builds it its own environment under `data/venvs`.

## Architecture

```text
src/kocr_bench/
  cli.py          the kocr-bench command
  http.py         slow cached client: robots.txt, 1 request per second, request log
  wikisource.py   index pages, page views, revisions, scans and their licenses, through /wiki/ only
  htmltext.py     plain text from HTML, 1 block per line
  goldset.py      book eligibility, page sampling, subsets, the gold files, checked downloads
  scan.py         scan quality without OCR: line pitch, contrast, paper noise
  normalize.py    the one normalization used for scoring
  metrics.py      CER, WER, book-level bootstrap intervals, paired differences
  run.py          runs 1 system, resumable
  report.py       the results tables
  systems/        1 module per OCR system; vendors.py holds the paid ones and the unsupported ones
gold/
  exclusions.json books and pages never used, with the reason
  pages.jsonl     the gold pages: source, revision, licenses, scan URL and hash, reference text
  books.json      every Wikisource book that has proofread pages, and why it is used or not
results/
  predictions/    1 JSONL file of outputs per system, and its run metadata
  results.json, results.md
docs/
  data-card.md    how the gold set was built and its known limits
  writeup.md      the short write-up for a future /ocr/ benchmark section on openkannada.org
```

## Rules

- No book that `kannada-ocr` trained on or tuned on may enter the gold set; `gold/exclusions.json` lists them.
- Choosing pages must not depend on any OCR output. Degraded pages are picked by scan measures alone.
- Every system runs on the same scans, with its own default settings unless the README says otherwise.
- Pin every external input: a SHA-256 for models and scans, a revision for Wikisource text and Hugging Face files.
- No paid API call without approved spend. Vendors stay `pending` in `systems/vendors.py` until then.
- Run 1 model at a time, through the machine's heavy-job lock and under a hard time limit, and cap CPU threads on shared machines. Delete a model's weights when its run is scored.
- Commit predictions with the code that scored them; CI recomputes `results/` and fails on any difference.
- Every behavior change gets a test. For each new rule, remove it, confirm a test fails, then restore it.
- Comments only for what the code cannot say.

## Commits

Sign your commits and sign off on them for the DCO (`git commit -S -s`); see CONTRIBUTING.md. Add no AI attribution lines such as Co-Authored-By trailers.

## Writing

Plain short sentences, American spelling, digits for numbers, no em dashes, no hype.
