# Notice

kannada-ocr-benchmark. Copyright 2026 The Open Kannada Authors. The code is under the MIT License or the Apache License 2.0, at your option. Data written for this project is under CC BY 4.0. [DATA-LICENSE.md](DATA-LICENSE.md) gives the license of each data file, and `REUSE.toml` covers every file.

This repository includes or is built from the third-party material below.

| Material | License | How it is used | In this repository |
| --- | --- | --- | --- |
| [Kannada Wikisource](https://kn.wikisource.org), by its contributors | CC BY-SA 4.0 | Reference text of the gold pages, and book details | Yes, in `gold/` (CC BY-SA 4.0) |
| Scans on [Wikimedia Commons](https://commons.wikimedia.org) and Kannada Wikisource | Public domain or CC BY-SA, per book | The images every system reads | No. Downloaded and checked by SHA-256. |
| [Tesseract](https://github.com/tesseract-ocr/tesseract) and its [`kan` model](https://github.com/tesseract-ocr/tessdata_best) | Apache-2.0 | A system under test | No |
| [kannada-ocr](https://github.com/openkannada/kannada-ocr) `kan_ft_ofl3` (v0.2.0) and `kan_ft_ofl4` (v0.3.0 release candidate) | Apache-2.0 | Systems under test | No |
| [EasyOCR](https://github.com/JaidedAI/EasyOCR) 1.7.2 | Apache-2.0 | A system under test | No |
| [Surya](https://github.com/datalab-to/surya) 0.24.0 and the Surya 2.5 weights | Code Apache-2.0; weights modified AI Pubs Open Rail-M | A system under test | No |
| [IndicPhotoOCR](https://github.com/Bhashini-IITJ/IndicPhotoOCR) at commit `0f4c2714`, by IIT Jodhpur | MIT | A system under test, in its own environment | No |
| [dots.mocr](https://huggingface.co/rednote-hilab/dots.mocr), 8-bit MLX build [`mlx-community/dots.mocr-8bit`](https://huggingface.co/mlx-community/dots.mocr-8bit) at revision `6d9e750b` | MIT, with a supplementary agreement | A system under test | No |
| [mlx-vlm](https://github.com/Blaizzy/mlx-vlm) 0.8.0 | MIT | Runs dots.mocr | No |
| Python packages in `uv.lock` | MIT, Apache-2.0, BSD and other permissive licenses | Dependencies | No |
