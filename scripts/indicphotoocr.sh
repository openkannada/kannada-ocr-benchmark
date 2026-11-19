#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0
#
# Builds the separate environment IndicPhotoOCR needs: it pins torch 2.5.0 and numpy 1.26.
#   scripts/indicphotoocr.sh            then: uv run kocr-bench run indicphotoocr
set -euo pipefail
cd "$(dirname "$0")/.."
COMMIT=0f4c2714809358c94ea5d56e87949fb9f94c3cbc
VENV=data/venvs/indicphotoocr
uv venv --python 3.12 "$VENV"
uv pip install --python "$VENV/bin/python" \
  "IndicPhotoOCR[cpu] @ git+https://github.com/Bhashini-IITJ/IndicPhotoOCR@$COMMIT"
