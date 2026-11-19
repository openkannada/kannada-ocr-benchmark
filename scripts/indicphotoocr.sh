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
SRC=data/src/IndicPhotoOCR
# An editable install: its setup.py leaves out subpackages that have no __init__.py.
if [ ! -d "$SRC" ]; then
  git clone --filter=blob:none https://github.com/Bhashini-IITJ/IndicPhotoOCR "$SRC"
fi
git -C "$SRC" checkout --quiet "$COMMIT"
[ -d "$VENV" ] || uv venv --python 3.12 "$VENV"
# Its pyarrow is unpinned, and current pyarrow needs NumPy 2.
uv pip install --python "$VENV/bin/python" -e "$SRC[cpu]" "pyarrow==17.0.0"
