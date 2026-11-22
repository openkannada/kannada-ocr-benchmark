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

| System | Modern print | Old print | Degraded scans | All pages | Seconds per page |
|---|---|---|---|---|---|
| Surya 2.5 (8-bit) | 2.5 [1.4, 3.9] | 4.7 [3.9, 5.5] | 3.7 [2.5, 5.4] | 4.0 [3.3, 4.8] | 26 |
| dots.mocr (8-bit) | 3.5 [2.7, 4.6] | 5.8 [5.0, 6.6] | 4.4 [3.2, 6.1] | 4.9 [4.2, 5.7] | 78 |
| Tesseract with the Open Kannada model | 2.8 [1.7, 4.3] | 7.4 [6.1, 9.1] | 6.1 [4.4, 8.1] | 6.1 [5.1, 7.4] | 1.7 |
| Tesseract with its stock Kannada model | 3.6 [2.3, 5.6] | 10.2 [8.4, 12.5] | 8.4 [6.1, 10.9] | 8.4 [6.9, 10.1] | 1.7 |
| EasyOCR | 6.4 [4.7, 8.7] | 17.7 [15.4, 20.4] | 12.2 [9.4, 15.4] | 13.7 [11.7, 16.1] | 2.8 |
| IndicPhotoOCR | 9.7 [7.9, 11.9] | 16.1 [14.3, 17.9] | 12.9 [10.6, 15.5] | 13.8 [12.4, 15.3] | 13 |

Both Tesseract rows use page mode 4, which treats the page as 1 column of text. Tesseract's default, page mode 3, adds about 2 points to both.

## What we found

- **Surya reads Kannada best.** It gets about 1 character in 25 wrong over all pages. It beats dots.mocr on every subset, and Tesseract on old print and degraded scans. On modern print, Surya and Tesseract with the Open Kannada model are within half a point of each other.
- **Accuracy costs time.** On 1 Mac, Surya takes 26 seconds a page and dots.mocr 78. Tesseract takes under 2. A 300-page book is about 2 hours for Surya and under 10 minutes for Tesseract.
- **The Open Kannada model cuts Tesseract's errors by about a quarter**, from 8.4% to 6.1% over all pages. It is better on every subset, and most of all on old print, from 10.2% to 7.4%.
- **Old print is the hardest test for every system.** Every system makes more errors on books printed before 1950 than on modern print or degraded scans.
- **Words fare worse than letters.** 1 wrong sign spoils a whole word, and Kannada words are long. Even Surya gets about 1 word in 4 wrong.
## Paid services

Google Gemini, Google Document AI and Sarvam Vision are next. Some services cannot be tested because they do not read Kannada at all:

- Microsoft Azure's document OCR lists no Kannada for printed text.
- Apple's built-in text recognition on macOS 27 reads Hindi and Marathi, but not Kannada.

## How we kept it fair

- **No home advantage.** Our own model was trained on Wikisource books, so every book it learned from or was tuned on is left out of the test.
- **Pages were picked without OCR.** Degraded pages were chosen by measuring each page image's contrast and speckle, never by how any system did on them.
- **The same rules for everyone.** Before counting errors, we treat text that looks identical in print as identical. For example, the digit ೦ and the anusvara ಂ count as the same, since volunteers often type one for the other. Rescoring with the kannadi normalizer changes no system's rank. Its canonical form keeps ೦ and ಂ apart, which adds 1.6 points to IndicPhotoOCR, since it often writes ೦ for the anusvara, and at most 0.1 to every other system.
- **Open data.** Every page records its source, its Wikisource revision and its license. The text is CC BY-SA, and the scans are public domain or CC BY-SA.

## What the numbers do not cover

- Scores are for whole pages, so they include reading order and layout as well as letters. Verse, tables and 2-page spreads cost every system more.
- The volunteers' text has a few mistakes of its own, so no system can score 0.
- There is no handwriting, and there are no born-digital PDFs.
