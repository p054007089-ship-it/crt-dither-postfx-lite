# CRT & Dither Post-FX Lite (MIT)

Open-source **Bayer 2x2 ordered dither & CRT scanline PNG renderer** (Python 3.9+ stdlib only).
Zero external dependencies, zero generative AI art, zero third-party hardware/software trademarks.

<p align="center">
  <strong><a href="https://hocheung5.gumroad.com/l/crt-scanline-dither-postfx-studio/LAUNCH" target="_blank" rel="noopener">&#9654; Get CRT &amp; Dither Post-FX Pro Studio — $4.99 w/ LAUNCH (Reg. $6.99)</a></strong>
</p>

## Included

* `png_io.py` — zero-dep 8-bit PNG reader/writer
* `crt_lite.py` — CLI (`presets`, `render`) with `none` / `bayer2x2`, scanlines, curvature & built-in `Slate Dusk (8)` palette
* `samples/harbor_beacon.png` — original procedural CC0 `160x100` showcase scene
* `tests/test_lite.py` — stdlib `unittest` suite

## Usage

```
python3 crt_lite.py presets
python3 crt_lite.py render samples/harbor_beacon.png --out out/dithered.png --dither bayer2x2 --scanline 0.30 --curvature 0.16
```

## Upgrade to Pro

* **Free Browser Studio**: drag-drop PNGs, split compare, live `bayer2x2` + scanlines preview & PNG download
* **Pro Studio (12 presets, 8 palettes, custom `.hex`/`.gpl`, Bayer `4x4`/`8x8` + Halftone, batch CLI, Godot 4 `.gdshader` & Unity URP `.shader`)**: [Get Pro — $4.99 w/ code LAUNCH (Reg. $6.99)](https://hocheung5.gumroad.com/l/crt-scanline-dither-postfx-studio/LAUNCH)

## Honest scope

* Lite supports `none` and `bayer2x2` dithering with the built-in `Slate Dusk (8)` palette only.
* Pure Python 3.9+ standard library; no third-party packages. AI coding and writing assistants were used during authoring.

Run tests anytime: `python3 -m unittest discover -s tests -v`

Sample PNGs (samples/*.png) are original procedural graphics released under CC0 1.0 Universal. Zero generative AI art and zero third-party hardware/software trademarks were used.
