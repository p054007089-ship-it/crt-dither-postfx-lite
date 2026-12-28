#!/usr/bin/env python3
"""CRT & Dither Post-FX Lite (MIT) - Bayer 2x2 + Scanline PNG renderer.

  crt_lite.py presets
  crt_lite.py render INPUT.png --out OUT.png [--dither bayer2x2|none --scanline 0.3 --curvature 0.16]

Zero external dependencies (Python 3.9+ stdlib only).
Uses the built-in Slate Dusk (8) palette only.
Bayer 4x4/8x8, halftone, 7 extra palettes, custom .hex/.gpl import, batch CLI,
and Godot 4 / Unity URP shader exporters are included in Pro.
"""

from __future__ import annotations

import argparse
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import png_io  # noqa: E402

BAYER_2 = [[0, 2], [3, 1]]
SLATE_DUSK = [
    [11, 15, 26], [28, 40, 66], [52, 78, 118], [86, 128, 170],
    [142, 184, 214], [220, 232, 244], [244, 154, 96], [250, 214, 144],
]
LITE_PRESETS = {
    "clean_scan_lite": {"dither": "none", "scanline": 0.28, "curvature": 0.14},
    "dither_slate_lite": {"dither": "bayer2x2", "scanline": 0.30, "curvature": 0.18},
}


def _nearest(r: float, g: float, b: float) -> list:
    best = SLATE_DUSK[0]
    bd = 1e18
    for c in SLATE_DUSK:
        d = (r - c[0]) ** 2 + (g - c[1]) ** 2 + (b - c[2]) ** 2
        if d < bd:
            bd = d
            best = c
    return best


def render_lite(w: int, h: int, rows: list, dither: str = "bayer2x2", scanline: float = 0.30, curvature: float = 0.16) -> list:
    if dither not in ("none", "bayer2x2"):
        raise ValueError("Lite supports dither modes: none, bayer2x2")
    scanline = max(0.0, min(0.9, float(scanline)))
    curvature = max(0.0, min(0.6, float(curvature)))
    out_rows = []
    iw, ih = 1.0 / max(1, w - 1), 1.0 / max(1, h - 1)
    for y in range(h):
        v = y * ih
        scan = 1.0 - scanline * (0.5 - 0.5 * math.cos(y * math.pi))
        out = bytearray(w * 4)
        for x in range(w):
            u = x * iw
            cx, cy = u * 2.0 - 1.0, v * 2.0 - 1.0
            k = 1.0 + curvature * 0.45 * (cx * cx + cy * cy)
            bu, bv = cx * k * 0.5 + 0.5, cy * k * 0.5 + 0.5
            if bu < 0.0 or bu > 1.0 or bv < 0.0 or bv > 1.0:
                out[x * 4:x * 4 + 4] = b"\x04\x06\x0b\xff"
                continue
            sx = max(0, min(w - 1, int(math.floor(bu * (w - 1) + 0.5))))
            sy = max(0, min(h - 1, int(math.floor(bv * (h - 1) + 0.5))))
            src = rows[sy]
            o = sx * 4
            r, g, b = float(src[o]), float(src[o + 1]), float(src[o + 2])
            if dither == "bayer2x2":
                t = ((BAYER_2[y & 1][x & 1] + 0.5) / 4.0 - 0.5) * 35.2
                qc = _nearest(r + t, g + t, b + t)
                r, g, b = float(qc[0]), float(qc[1]), float(qc[2])
            out[x * 4] = max(0, min(255, int(math.floor(r * scan * 1.12 + 0.5))))
            out[x * 4 + 1] = max(0, min(255, int(math.floor(g * scan * 1.12 + 0.5))))
            out[x * 4 + 2] = max(0, min(255, int(math.floor(b * scan * 1.12 + 0.5))))
            out[x * 4 + 3] = 255
        out_rows.append(out)
    return out_rows


def cmd_presets(_a):
    for k, v in LITE_PRESETS.items():
        print("%-20s dither=%-8s scanline=%.2f curvature=%.2f" % (k, v["dither"], v["scanline"], v["curvature"]))
    return 0


def cmd_render(a):
    w, h, rows = png_io.read_png(a.input)
    out = render_lite(w, h, rows, dither=a.dither, scanline=a.scanline, curvature=a.curvature)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    data = png_io.write_png(a.out, w, h, out)
    print("wrote %s (%dx%d, %d bytes)" % (a.out, w, h, len(data)))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("presets").set_defaults(fn=cmd_presets)
    p = sub.add_parser("render")
    p.add_argument("input")
    p.add_argument("--out", required=True)
    p.add_argument("--dither", default="bayer2x2")
    p.add_argument("--scanline", type=float, default=0.30)
    p.add_argument("--curvature", type=float, default=0.16)
    p.set_defaults(fn=cmd_render)
    a = ap.parse_args(argv)
    try:
        return a.fn(a)
    except (FileNotFoundError, ValueError) as exc:
        print("ERROR " + str(exc))
        return 2


if __name__ == "__main__":
    sys.exit(main())
