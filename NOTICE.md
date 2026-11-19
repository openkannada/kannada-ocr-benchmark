# Notice

kannada-ocr-benchmark. Copyright 2026 The Open Kannada Authors. The code is under the MIT License or the Apache License 2.0, at your option. Data written for this project is under CC BY 4.0. [DATA-LICENSE.md](DATA-LICENSE.md) gives the license of each data file, and `REUSE.toml` covers every file.

This repository includes or is built from the third-party material below.

| Material | License | How it is used | In this repository |
| --- | --- | --- | --- |
| [Kannada Wikisource](https://kn.wikisource.org), by its contributors | CC BY-SA 4.0 | Reference text of the gold pages, and book details | Yes, in `gold/` (CC BY-SA 4.0) |
| Scans on [Wikimedia Commons](https://commons.wikimedia.org) and Kannada Wikisource | Public domain or CC BY-SA, per book | The images every system reads | No. Downloaded and checked by SHA-256. |
| [Tesseract](https://github.com/tesseract-ocr/tesseract) and its [`kan` model](https://github.com/tesseract-ocr/tessdata_best) | Apache-2.0 | A system under test | No |
| [kannada-ocr](https://github.com/openkannada/kannada-ocr) `kan_ft_ofl3` (v0.2.0) | Apache-2.0 | A system under test | No |
| [EasyOCR](https://github.com/JaidedAI/EasyOCR) 1.7.2 | Apache-2.0 | A system under test | No |
| [Surya](https://github.com/datalab-to/surya) 0.24.0 and the Surya 2.5 weights | Code Apache-2.0; weights modified AI Pubs Open Rail-M | A system under test | No |
| Python packages in `uv.lock` | MIT, Apache-2.0, BSD and other permissive licenses | Dependencies | No |
