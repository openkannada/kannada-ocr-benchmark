# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Runs inside IndicPhotoOCR's own environment. Reads 1 image path per line on standard input and
writes 1 line per image: a marker, a tab, then a JSON list of [left, top, right, bottom, text]."""

import json
import os
import sys

import cv2
import torch
from IndicPhotoOCR.ocr import OCR

MARKER = "KOCR-BENCH"

torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
cv2.setNumThreads(int(os.environ.get("OMP_NUM_THREADS", "4")))
ocr = OCR(device="cpu", identifier_lang="kannada", detector="textbpn")
for line in sys.stdin:
    path = line.strip()
    image = cv2.imread(path)
    boxes = []
    for bbox in ocr.detect(path):
        crop = ocr.crop_bbox(image, bbox)
        if crop is None:
            continue
        try:
            text = ocr.recognise(crop, "kannada")
        finally:
            os.remove(crop)
        xs = [float(p[0]) for p in bbox]
        ys = [float(p[1]) for p in bbox]
        boxes.append([min(xs), min(ys), max(xs), max(ys), text])
    print(MARKER + "\t" + json.dumps(boxes, ensure_ascii=False), flush=True)
