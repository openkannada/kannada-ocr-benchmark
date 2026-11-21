# How well does OCR read Kannada?

Draft for a future benchmark section at openkannada.org/ocr/. Numbers come from `results/results.json` and are measured on 1 Mac.

Nobody publishes independent numbers on how well OCR reads printed Kannada, and especially books printed before 1950. So we built a test anyone can rerun, and ran every open OCR system we could find that reads Kannada.

## The test

235 pages from 48 books on Kannada Wikisource, where volunteers have typed and checked each page against its scan. The books were printed from 1848 to 2024. We split them 3 ways:

- **Modern print:** 37 pages from 7 books printed from 1965 to 2024.
- **Old print:** 118 pages from 33 books printed from 1848 to 1948, set in letterpress with older typefaces and spellings.
- **Degraded scans:** 80 pages from 14 books whose scans have gray paper, text showing through from the other side, or broken type, picked by measuring the images.

Every system reads the same page images, rendered 1280 pixels wide from the scanned books. We compare each output with the volunteers' text and count the characters it gets wrong: the character error rate, or CER. 5% means about 1 wrong letter or sign in 20.

## Results

Character error rate, in percent. Lower is better. Brackets show the range the score would likely fall in on other books like these (95% interval).

SITE_TABLE

## What we found

FINDINGS

## Paid services

Google Gemini, Google Document AI and Sarvam Vision are next. Some services cannot be tested because they do not read Kannada at all:

- Microsoft Azure's document OCR lists no Kannada for printed text.
- Apple's built-in text recognition on macOS 27 reads Hindi and Marathi, but not Kannada.

## How we kept it fair

- **No home advantage.** Our own model was trained on Wikisource books, so every book it learned from or was tuned on is left out of the test.
- **Pages were picked without OCR.** Degraded pages were chosen by measuring each page image's contrast and speckle, never by how any system did on them.
- **The same rules for everyone.** Before counting errors, we treat text that looks identical in print as identical. For example, the digit ೦ and the anusvara ಂ count as the same, since volunteers often type one for the other. Rescoring with the stricter kannadi normalization changes no system's rank.
- **Open data.** Every page records its source, its Wikisource revision and its license. The text is CC BY-SA, and the scans are public domain or CC BY-SA.

## What the numbers do not cover

- Scores are for whole pages, so they include reading order and layout as well as letters. Verse, tables and 2-page spreads cost every system more.
- The volunteers' text has a few mistakes of its own, so no system can score 0.
- There is no handwriting, and there are no born-digital PDFs.
