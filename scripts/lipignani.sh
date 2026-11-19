#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0
#
# Builds Lipi Gnani (MILE lab, IISc) as a local Docker image, for private scoring only.
# The engine has no license, so its code and models stay under data/ and are never committed.
#   scripts/lipignani.sh build      clone the pinned commit, fetch its LFS models, build the image
#   scripts/lipignani.sh clean      remove the container, the images and the clone
set -euo pipefail
cd "$(dirname "$0")/.."
COMMIT=9cc56cb69110ebfe840c1e29c91bd4e3a0d57ab5
BASE=mileiisc/tensorflow-with-opencv@sha256:6a11280cc11d37df0d38bfeaa977bd612c6db6aa359db296f4c6070dbc2ca05e
IMAGE=kocr-bench-lipignani
SRC=data/src/MILE-OCR-Engine
case "${1:-}" in
  build)
    if [ ! -d "$SRC" ]; then
      GIT_LFS_SKIP_SMUDGE=1 git clone --filter=blob:none https://github.com/MILE-IISc/MILE-OCR-Engine "$SRC"
    fi
    git -C "$SRC" -c filter.lfs.smudge= -c filter.lfs.required=false checkout --quiet "$COMMIT"
    # Git LFS is not needed: GitHub serves each LFS object over HTTPS.
    for f in $(git -C "$SRC" ls-files 'etc/Kannada/*.model'); do
      curl -fsSL -o "$SRC/$f" "https://media.githubusercontent.com/media/MILE-IISc/MILE-OCR-Engine/$COMMIT/$f"
    done
    sed "s|^FROM .*|FROM $BASE|" "$SRC/Dockerfile" > "$SRC/Dockerfile.pinned"
    docker build --platform linux/amd64 -f "$SRC/Dockerfile.pinned" -t "$IMAGE" "$SRC"
    ;;
  clean)
    docker rm -f "$IMAGE" >/dev/null 2>&1 || true
    docker rmi -f "$IMAGE" "${BASE%@*}" >/dev/null 2>&1 || true
    docker image prune -f >/dev/null 2>&1 || true
    rm -rf "$SRC" data/lipignani-work
    ;;
  *)
    echo "usage: $0 build|clean" >&2
    exit 2
    ;;
esac
