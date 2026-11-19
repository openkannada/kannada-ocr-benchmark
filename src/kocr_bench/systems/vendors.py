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
