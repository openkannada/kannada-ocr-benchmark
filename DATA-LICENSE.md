# Data licenses

The code is under the MIT License or the Apache License 2.0, at your option (`LICENSE-MIT`, `LICENSE-APACHE`). The data has its own licenses. Data written here is under CC BY 4.0. Share-alike applies only to files that hold text copied from a share-alike source, and it stays with those files. The full license texts are in `LICENSES/`, and `REUSE.toml` gives the license of every file.

| Path | License | Source |
|---|---|---|
| `gold/pages.jsonl`, `gold/books.json` | CC BY-SA 4.0 | Reference text and book details from Kannada Wikisource (CC BY-SA 4.0), each page pinned to a revision. |
| `results/predictions/` | CC BY-SA 4.0 | OCR output of the gold scans. It reproduces the same works as the reference text, so it keeps their license. |
| `gold/exclusions.json`, `results/results.json`, `results/results.md`, `results/corpus-overlap.json` | CC BY 4.0 | Written or computed here. |

## The scans

The scans are not stored in this repository. `kocr-bench fetch` downloads them from Wikimedia and checks each against the SHA-256 in `gold/pages.jsonl`. Each page records the license of its scan as tagged on its Commons or Wikisource file page (`scan_license`, `scan_license_page`):

- books printed before 1950 are tagged public domain;
- books printed in 1950 or later are under CC BY-SA 4.0 or another CC license, released by their authors or rights holders through Kannada Wikisource.

A book tagged public domain but printed in 1950 or later is left out, since such a tag is probably wrong. So are 4 pre-1950 books whose authors died after 1965; `gold/exclusions.json` gives each reason. The tags were not checked against author death dates for the other books.

## Credit

When you use or redistribute the data, credit this project and Kannada Wikisource and its contributors (CC BY-SA 4.0), and link each page's `page_url`. `NOTICE.md` lists the sources with links.
