# AGENTS.md — SRJV Project Catchup

## Project Overview

This repository is a fork of [PythonBlue/SRJV](https://github.com/PythonBlue/SRJV), a Python 3 toolkit for authoring custom **Roland SR-JV80** expansion ROM images (for burning onto a [Sector101 SR-JV ROMulator](https://www.sector101.co.uk/sr-jv-romulator.html) card) and extracting waves/SFZs from existing SR-JV80 ROMs.

- `origin`: `https://github.com/chab/SRJV.git` (this fork)
- `upstream`: `https://github.com/PythonBlue/SRJV.git` (official repo)

The main goal of this fork is **universal SR-JV80 ROM compatibility on both JV-1080 and JD-990 hardware**, plus a clean versioned `input/` -> `output/` authoring workflow.

## Commit & Safety Rules

- **Do NOT add AI authoring footers** to commits (no `Generated with ...` and no `Co-Authored-By:` lines).
- **Never commit user sample or ROM data** under `input/` or `output/` (`.gitignore` ignores `input/*`, `output/*`, `Result.bin`, and `__pycache__/`).
- **Never run destructive recursive deletes** (`rm -rf`, `git clean -x`, etc.) on user sample/music folders.

## Repository Architecture

- `runme.py`: CLI entry point (`-i`, `-o`, `-p`, `-v`, `-n`/`--dry-run`). Copies the input folder to `tmp/`, runs `ROMImport.run()`, then (unless `--dry-run`) scrambles `Result.bin` via `ROMScramble.run()`.
- `ROMImport.py`: Packs WAVs across 8 × 1 MiB blocks in `Template.bin` -> `Result.bin`, writes sample table (18 bytes/sample), multisample table (60 bytes/multisample, 12-char ASCII names), and optional JV-80 / JD-990 / JV-2080 SysEx patches (`Import80.py`, `Import990.py`, `Import2080.py`).
  - **Important**: If a WAV contains a `smpl` chunk, `ROMImport.py` reads `pitch_keycenter`, `loop_start`, `loop_end`, and `loop_type` from the WAV `smpl` chunk and ignores those fields in the `.sfz`.
- `DPCM.py`: Roland FCE-DPCM encoder (`Encode()` and `DPCMEncode()`). Writes `*_exp.bin` (4-bit exponent nibbles, 1 byte per 32 samples) and `*_delt.bin` (signed 8-bit deltas, 32-byte aligned).
- `ROMScramble.py`: Scrambles unscrambled `Result.bin` into a hardware-ready 8 MiB SR-JV80 `.bin` image (header starts with `Roland JV80`).
- `Brighten.py`: Optional standalone pre-emphasis script for WAVs.
- `Template.bin`: Blank 8 MiB unscrambled SR-JV80 template ROM (sample rate field at offset `0x40` = 320 -> 32,000 Hz).
- `Extract/descramble.py`, `Extract/extract_samples.py`: Descramble SR-JV80/SRX ROMs and extract 24-bit WAVs + SFZ files. Note: `descramble.descramble(path)` returns a `(bytearray, rom_type)` tuple.

## SR-JV80 ROM Layout (Unscrambled)

- 8 blocks × 1 MiB (`1,048,576` bytes), big-endian metadata.
- Per block: `1 KiB` header (`0x000..0x3FF`), `31 KiB` exponent table (`0x400..0x7FFF`, 2 frames/byte: low nibble = even 16-sample frame, high nibble = odd frame), `992 KiB` signed 8-bit DPCM delta data (`0x8000..0xFFFFF`).
- Global pointers in block 0 header:
  - `0x60` (`u16`): sample count; `0x62` (`u16`): multisample count
  - `0x80` (`u32`): sample table offset; `0x84` (`u32`): multisample table offset
- Loop types in sample table (`offset + 12`): `0` = forward, `1` = ping-pong (`alternate`), `2` = one-shot, `6` = reverse.

## Hardware-Verified JV-1080 vs JD-990 Findings

Real hardware testing on both a **JD-990** (Fujitsu `MB87731A` EP chip, 44.1 kHz) and a **JV-1080** (XP chip, 32 kHz), plus analysis of **2,622 extracted samples across 22 official Roland SR-JV80 cards** and **2,352 raw forward loops across 4 descrambled factory ROMs**, established the following facts:

1. **Matching loop exponents (`eE == eL`) is mandatory on real JD-990 silicon**:
   - On forward loops (`loopType == 0`), the real `MB87731A` EP chip caches the last frame's exponent (`eE`) across the `end -> loop` wrap instead of switching immediately to `eL`. Even a 1-step mismatch (`eE = 5, eL = 4`) breaks loops on a real JD-990.
   - Official Roland SR-JV80 factory ROMs enforce `eE == eL` on **2,352 / 2,352 (100.0%)** forward-loop samples.
   - Neither JV-1080 (XP) nor the JADE/Gearmulator plugin reproduces this quirk (both switch to `eL` immediately), so clean playback in JADE does **not** prove `eE == eL` works on real JD-990 hardware.
   - `DPCM.py` enforces `eE == eL` (raising `eE` or re-encoding the 16-sample `loopFrame` and updating `loopValue`/`value`/`minexp`) while keeping exact `sum(deltas[loop..end]) == 0`.
2. **WAV `data`-chunk over-read bug (fixed in `DPCM.py`)**:
   - Endless WAV's *"Truncate at end"* puts `smplEnd == sampleCount - 1` right before the `b'smpl'` chunk. Previously `DPCM.Encode()` called `wav.read()` past the `data` chunk, reading ASCII `"smp"` as an audio sample (`+57,562`), and a missing `else:` in `DPCMEncode()` forced `eE = 9`. `DPCM.py` now pads strictly in memory.
3. **17-bit JD-990 headroom & Roland de-emphasis curve**:
   - Both synths apply an internal low-pass de-emphasis/reconstruction curve (`H(z) = (1 + z^-1/3)(1 + z/3)`, ~`+5 dB` low / `-7 dB` high) before the Part/Tone VCA.
   - The JD-990 EP chip saturates at 17 signed bits (`[-65536, +65535]`) **before** the VCA (lowering Part Level on the synth cannot fix a hot WAV), whereas the JV-1080 XP chip has 18-bit headroom (`+6 dB` more).
   - Official Roland factory cards master post-de-emphasis peak (`y2max`) tightly to **`~55,000` (`-1.5 dBFS`)** (p99 `57,084`; `SR-JV80-04 Vintage Synth` = `45,611` / `-3.15 dBFS`).
   - `DPCM.py` triggers its loop-wrapped pre-emphasis filter (`H^-1(z)`) at `y2max >= 0.90` (`58,982` — leaving 99.7% of extracted factory WAVs untouched) and caps peaks to `0.84` (`55,050` / `-1.5 dBFS`).
4. **Preceding frame exponent (`prevExp`) at key-on**:
   - Hardware A/B testing on the JD-990 (`prevExp = 0` vs `prevExp = 9` on byte-identical waves) confirmed `prevExp` has **no** effect on key-on playback; no inter-sample guard frame is needed.

## Testing & Verification Workflow

- **Build a ROM**:
  ```bash
  python3 runme.py -i input/v15 -o output/SRJV-v15
  ```
- **Dry-run (validate/encode without scrambling)**:
  ```bash
  python3 runme.py -i input/v15 -o output/SRJV-v15 --dry-run -v
  ```
- **Quick software test in JADE (Gearmulator JD-990 plugin)**:
  - Copy the `.bin` into JADE's `roms/` folder with `SRJV` or `SR-JV` in the filename (case-insensitive) — JADE discovers SR-JV expansions purely by filename + `.bin` extension + 1–8 MiB size.
  - Remember JADE verifies headers, tables, tuning, and 17-bit clipping, but does **not** catch `eE != eL` hardware glitches.
- **Static verification checks after changing `DPCM.py` or `ROMImport.py`**:
  - Descramble the output `.bin` with `Extract/descramble.py`.
  - Verify for every sample: `ss // 1048576 == se // 1048576` (no cross-block overflow), 0 17-bit clips (`-65536 <= acc <= 65535`), `y2max < 60000`, and for every forward loop (`lt == 0`, length `>= 4`): `eE == eL` and `sum(deltas[L..E]) == 0`.
  - Verify extracted official factory WAVs are not unnecessarily re-filtered.
