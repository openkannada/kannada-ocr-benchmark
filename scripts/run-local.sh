#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0
#
# Runs every local system over the gold set, 1 at a time, each under a time limit in seconds.
# Set HEAVY to a command prefix (for example a machine-wide lock) to wrap each run.
#   scripts/run-local.sh [system ...]
set -euo pipefail
cd "$(dirname "$0")/.."
limit_for() {
  case "$1" in
    tesseract-*) echo 3600 ;;
    easyocr) echo 10800 ;;
    surya) echo 21600 ;;
    dots-mocr) echo 28800 ;;
    indicphotoocr) echo 14400 ;;
    *) echo 7200 ;;
  esac
}
if [ $# -eq 0 ]; then
  set -- tesseract-kan-psm3 tesseract-kan-psm4 tesseract-kan_tessdata-psm3 tesseract-kan_tessdata-psm4 \
    tesseract-kan_ft_ofl3-psm3 tesseract-kan_ft_ofl3-psm4 \
    tesseract-kan_ft_ofl4-psm3 tesseract-kan_ft_ofl4-psm4 easyocr surya indicphotoocr dots-mocr
fi
uv sync --locked --extra easyocr --extra surya --extra vlm
uv run kocr-bench fetch
uv run kocr-bench models
failed=""
for system in "$@"; do
  echo "== $system"
  ${HEAVY:-} perl -e 'alarm shift; exec @ARGV' "$(limit_for "$system")" uv run kocr-bench run "$system" ||
    failed="$failed $system"
done
uv run kocr-bench report
if [ -n "$failed" ]; then
  echo "stopped or failed, rerun to resume:$failed" >&2
  exit 1
fi
