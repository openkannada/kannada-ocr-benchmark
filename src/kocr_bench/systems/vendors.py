# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Paid OCR services, and services that do not read Kannada.

Paid services are not run until spending is approved and a key is supplied.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import System

PENDING = "pending: needs approved spend and an API key"

SYSTEMS = [
    System(
        key="gemini",
        label="Google Gemini (vision, prompted to transcribe)",
        kind="vendor",
        license="proprietary",
        details={"status": PENDING, "pricing": "https://ai.google.dev/gemini-api/docs/pricing"},
    ),
    System(
        key="google-document-ai",
        label="Google Document AI, Enterprise Document OCR",
        kind="vendor",
        license="proprietary",
        details={"status": PENDING, "languages": "https://docs.cloud.google.com/document-ai/docs/languages"},
    ),
    System(
        key="sarvam-vision",
        label="Sarvam Vision, document digitization",
        kind="vendor",
        license="proprietary",
        details={"status": PENDING, "pricing": "https://docs.sarvam.ai/api-reference-docs/pricing"},
    ),
]


@dataclass(frozen=True)
class Unsupported:
    name: str
    fact: str
    source: str
    checked: str


UNSUPPORTED = [
    Unsupported(
        name="Azure AI Document Intelligence, Read",
        fact="Kannada is not in the printed-text OCR language table; it appears only under "
        "language detection.",
        source="https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/language-support/ocr",
        checked="2026-11-19",
    ),
    Unsupported(
        name="Apple Vision (VNRecognizeTextRequest and RecognizeTextRequest), macOS 27",
        fact="The supported recognition languages include Hindi and Marathi but not Kannada.",
        source="supportedRecognitionLanguages, queried on macOS 27 (Darwin 27.0.0)",
        checked="2026-11-19",
    ),
]


@dataclass(frozen=True)
class OtherWork:
    name: str
    status: str
    source: str
    checked: str


OTHER_WORK = [
    OtherWork(
        name="Sanchaya OCR web tool (sanchaya/ocrsanchaya, MIT)",
        status="Runs tesseract.js 2.0.0-alpha.13 in the browser with the kan model from "
        "tessdata.projectnaptha.com/4.0.0, which is byte for byte the kan model of tesseract-ocr/tessdata. "
        "That model is scored here as tesseract-kan_tessdata, with Tesseract 5.5.4.",
        source="https://github.com/sanchaya/ocrsanchaya",
        checked="2026-11-19",
    ),
    OtherWork(
        name="Sanchaya Tesseract training (sanchaya/tesseract-training-kannada, Apache-2.0)",
        status="No released model: its tessdata_best folder holds only a placeholder file, so there is "
        "nothing to score.",
        source="https://github.com/sanchaya/tesseract-training-kannada",
        checked="2026-11-19",
    ),
    OtherWork(
        name="Tesseract contributed models (sanchaya/tessdata_contrib, Apache-2.0)",
        status="No Kannada model.",
        source="https://github.com/sanchaya/tessdata_contrib",
        checked="2026-11-19",
    ),
    OtherWork(
        name="Lipi Gnani, MILE lab, IISc (MILE-IISc/MILE-OCR-Engine)",
        status="Source and models are on GitHub (SVM classifiers and a Keras CRNN), with no license in "
        "this or any other MILE-IISc repository, so no license grants use. It builds as a Linux amd64 "
        "Docker image on MILE's tensorflow-with-opencv base. Not scored here until the license is settled; "
        "its web app (MILE-IISc/ocr-web-app) must be self-hosted, and no gold page was sent anywhere.",
        source="https://github.com/MILE-IISc/MILE-OCR-Engine",
        checked="2026-11-19",
    ),
    OtherWork(
        name="IndicOCR (bodhan-ai/indic-ocr)",
        status="Gated behind a custom license on Hugging Face; not scored until the license is accepted.",
        source="https://huggingface.co/bodhan-ai/indic-ocr",
        checked="2026-11-19",
    ),
]
