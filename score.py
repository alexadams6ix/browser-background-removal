"""Compares the masks in out/ with the true ones in masks/. Needs numpy and pillow.

Two kinds of pixels are left out: the soft shadow under an object and the edge itself (true value between 2% and 98%).
IoU = overlap of cut-out and object, divided by everything either of them covers. 1 is perfect.
"""
import json, os, statistics
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TRUE = {f[:3]: np.asarray(Image.open(f"{HERE}/masks/{f}")) for f in sorted(os.listdir(f"{HERE}/masks"))}

print(f"{'model':32} pictures  usable(>0.9)  clean(>0.97)  failed(<0.8)  mean IoU  first ms  then ms (median)")
for key in sorted(d for d in os.listdir(f"{HERE}/out") if os.path.isdir(f"{HERE}/out/{d}")):
    ms = [r["ms"] for r in map(json.loads, open(f"{HERE}/out/{key}.jsonl")) if r["at"] == "run"]
    iou = []
    for name, true in TRUE.items():
        path = f"{HERE}/out/{key}/{name}.bin"
        if os.path.exists(path):
            cut = np.fromfile(path, np.uint8).reshape(true.shape) > 127
            thing, rest = true >= 250, true <= 5
            iou.append((cut & thing).sum() / (thing.sum() + (cut & rest).sum()))
    count = lambda test: sum(map(test, iou))
    print(f"{key:32} {len(iou):8} {count(lambda x: x > .9):13} {count(lambda x: x > .97):14} {count(lambda x: x < .8):13} {np.mean(iou):9.3f} {ms[0]:9.0f} {statistics.median(ms[1:] or ms):9.0f}")
