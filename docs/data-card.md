# Gold set data card

`gold/pages.jsonl` holds 235 pages from 48 books on Kannada Wikisource. Every page has its proofread text, pinned to a revision, and a link to its scan with a SHA-256. The pages were collected on 19 November 2026 and the subsets rebuilt on 22 November 2026, with `kocr-bench collect` and `kocr-bench select`. Every network request is logged locally to `data/requests.jsonl`.

## Subsets

| Subset | Pages | Books | Printed | Reference characters | Scan licenses |
|---|---|---|---|---|---|
| modern | 37 | 7 | 1965 to 2024 | 50,231 | CC BY-SA 3.0 (24), CC BY-SA 4.0 (13) |
| old | 118 | 33 | 1848 to 1948 | 135,558 | public domain (118) |
| degraded | 80 | 14 | 1868 to 2024 | 112,302 | CC BY-SA 4.0 (53), public domain (24), CC BY-SA 3.0 (3) |

221 pages are validated (quality 4 on Wikisource: checked by a second proofreader) and 14 are proofread (quality 3).

## How books were chosen

Every index page in the 5 index categories of Kannada Wikisource was read: 389 books, of which 229 have at least 1 proofread or validated page. A book is used only if its index gives a year, its scan has a license on its Commons or Wikisource file page, that license is public domain, CC0, CC BY or CC BY-SA, and `gold/exclusions.json` does not list it. Of the 229:

| Verdict | Books |
|---|---|
| No year on the index page, so the subset is unknown | 118 |
| `kannada-ocr` v0.2.0 (`kan_ft_ofl3`) and the v0.3.0 release candidate (`kan_ft_ofl4`) trained on its lines (32) or chose their checkpoint on them (4), so it would favor our own model | 36 |
| Tagged public domain but printed in 1950 or later, so the tag is probably wrong | 8 |
| Tagged public domain, but by an author who died after 1965 (V. K. Gokak, Gorur Ramaswamy Iyengar, Nanjanagudu Tirumalamba), so the scan may still be in copyright in India | 4 |
| No license found for the scan | 2 |
| **Used** | **61** |

The 176 pages of `kannada-ocr`'s own `wikisource-old` evaluation set are also left out, so the 2 sets share no page. 13 of the 61 books gave no page that passed the checks below, so the gold set draws on 48. `gold/books.json` lists all 229 with the verdict for each.

## How pages were chosen

- Up to 10 pages per book, spread evenly through it, skipping the first and last 5% of its proofread pages (covers and front matter). Validated pages are preferred when a book has any.
- A page is dropped if it holds a table, has under 400 characters of text, or has under 80% Kannada letters (44 of 431 fetched pages).
- A page is also dropped if over 1% of its Kannada words have a spelling that correct Kannada never has: a digit inside a word (ಅಚ೯ಕನ, with ೯ typed for the arkavattu), a digit before a vowel sign, or a Latin letter other than s touching Kannada (ಗಳc). Raw OCR left in a page shows up this way. 3 pages were dropped, 2 of them marked validated. Latin s is allowed, since proofreaders type it for the avagraha ಽ.
- A page is also dropped if its reference holds a letter of another Indic script, such as Telugu ఎ left by the OCR that seeded the page (6 validated pages), or wiki markup typed into the text, such as `<br/` or `</poem>` (4 pages). The Devanagari dandas । and ॥ are allowed, since Kannada text uses them. Leftovers like these would favor any system that makes the same mistakes as the OCR that seeded Wikisource.
- No OCR output was used at any step. The checks read only the reference text, its markup and the scan's pixels.

## Subsets and the degraded rule

Each page goes to exactly 1 subset. A page is **degraded** if the 1280-pixel render the systems read meets either of these limits, measured by `scan.py` without OCR:

- **faded or discolored**: the median paper gray level minus the median ink gray level is 190 or less (0 to 255 scale). On the 373 eligible pages this measure has a clear gap: none falls strictly between 183 and 203. Pages below it have gray paper or text showing through from the other side of the leaf.
- **speckled or broken type**: 10% or more of the ink blobs are 1 or 2 pixels. This measure has no gap, so the limit is a judgment: about the 95th percentile, where thin strokes visibly break up.

Other pages go to **modern** if the book was printed in 1950 or later and to **old** otherwise. Of the 80 degraded pages, 69 are faded or discolored and 15 speckled; 4 meet both limits. 56 of them come from 9 books printed in 1950 or later: many recent Wikisource scans have gray paper.

The measures are taken on the render, not on the smaller thumbnail the page view loads, because shrinking a page lowers both measures and would make the subset depend on the thumbnail's size. Every system reads the same width, so resolution itself is not a limit.

Then each book gives at most 8 modern, 4 old and 8 degraded pages, spread through the book. Old print has 3 times as many books as modern print, so it takes fewer pages from each.

## Reference text

- The text is what the Wikisource page view shows: running header, body, footnotes and page number. Block elements become line breaks. Reference markers, hidden elements and styles are dropped.
- Each row stores `page_url`, `revision` and a `permalink` to that revision. Wikisource text can change after the build; this file does not.
- Proofreaders join hyphenated words and sometimes paragraphs, and some type drop capitals or decorative headings as separate lines. Page-level error rates therefore include some layout and convention noise on top of recognition errors.
- Wikisource proofreading is good but not perfect. Many validated pages type the digit ೦ for the anusvara ಂ, or Latin o, which look the same in print (17% of the words on 1 page). Scoring maps both to ಂ in references and outputs alike (see the README). Other slips remain, such as a typo here and there. They cost every system a little and keep any system from reaching 0%. A slip that matches 1 system's typical misreading would favor that system; the checks above remove the kinds we could find.

## Scans

- Every system reads the page rendered 1280 pixels wide by Wikimedia's thumbnail service, from the book's PDF or DjVu file. The page view itself loads a smaller thumbnail, 500 pixels wide for most modern books, which is too small to be a fair test.
- Each row records the render as `image_url`, `image_sha256`, `image_width` and `image_height`, with its `scan_quality`. `kocr-bench fetch` downloads the renders and refuses any file whose hash differs.
- Scans are not stored in this repository.

## Overlap with training text

`kannada-ocr` rendered its synthetic training lines from a corpus of 400,000 lines from the Kannada Wikipedia and Wikisource dumps. `kocr-bench overlap` measures how much gold text that corpus contains, as shared 20-character windows with spaces removed: 0.11% of a page's windows on average, and at most 1.5% on any page (`results/corpus-overlap.json`). The real training lines come only from the excluded books. `kan_ft_ofl4` adds synthetic lines rendered in 2 revival fonts from the same corpus, so the same measure covers it.

## Known limits

- **Few modern books.** Only 12 dated books printed since 1950 give gold pages, and the clean pages of 7 of them make up the modern subset, so its intervals are wide. Modern results describe Wikisource scans of recent books, not clean office documents.
- **Layout is part of the score.** Scores are page level, so reading order counts. Systems differ here: Tesseract's page mode 3 against mode 4 moves its degraded-page CER by several points. EasyOCR and IndicPhotoOCR return word boxes, which `systems/layout.py` joins into lines for 1 column only, so a 2-column page or a 2-page spread costs them more than a system with its own layout analysis.
- **License tags were taken from Commons.** Apart from the exclusions above, author death dates were not checked.
- **No handwriting, no tables, no born-digital PDFs.**

## Sources considered and not used

- **MILE-IISc page images.** No license is stated, so they stay out.
- **Servants of Knowledge scans digitized with Sanchaya.** They are on the Internet Archive: 89,779 items, 13,735 tagged Kannada. On a 3,000-item sample, most have no license or a non-commercial one, and none comes with proofread text, so the gold set stays on Wikisource.

## Next steps noted, not done here

- **Old-print training data.** `kan_ft_ofl4` renders synthetic lines in 2 of Sanchaya's revival fonts, `karnata-f-kittel-font` and `karnata-wesleyan-mission-press-typeface`, both under OFL-1.1. `karnata-german-mission-press-typeface` draws some syllables wrong and was left out. `karnata-sharada-press-typeface` has not been checked yet.
- **Upstream contribution.** `tessdata_contrib` has no Kannada model; it is the route for offering the Open Kannada model to Tesseract users, as an Odia model was.
