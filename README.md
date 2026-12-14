# SRJV

Build custom **Roland SR-JV80** expansion ROM images compatible with both **JV-1080** and **JD-990** hardware (for use with the [Sector101 SR-JV ROMulator](https://www.sector101.co.uk/sr-jv-romulator.html)).

---

## Step-by-Step Guide: Building a Custom SR-JV80 Image

### Useful tools

- **Python 3** (no extra packages needed): macOS `brew install python` / Windows `winget install Python.Python.3.12` (or https://www.python.org/downloads/)
- **Audacity** (sample rate, mono, trim, normalize, etc.): https://www.audacityteam.org/
- **Oxo Audio Editor** (find/crossfade loop points, sample rate, mono, trim, normalize, etc.): https://oxo-music.com/products/oxo_audio_editor
- **Endless WAV** (find/crossfade loop points, root key): https://www.bjoernbojahr.de/endlesswav.html
- **JADE** (fast software testing before burning): https://theusualsuspects.io/downloads/jade

### 1. Prepare your WAV samples

For clean, universal playback on both **JV-1080** and **JD-990** (matching official Roland SR-JV80 factory cards):

- **Format**: Mono WAV, **24-bit** linear PCM (32-bit int/float also supported; 16-bit works but is not recommended).
- **Sample rate**: **32,000 Hz** (native SR-JV80 rate — best balance of quality and ROM space; other rates are pitch-compensated automatically).
- **Normalize level**: **`-2 dBFS` to `-3 dBFS`** (avoid `0 dBFS`). Official Roland SR-JV80 waves leave ~1.5–3 dB of headroom; hotter WAVs can clip inside the JD-990's 17-bit PCM stage before the Part/Tone volume control. For warm/bass-heavy pads, `-4 dBFS` is an extra-safe target. *(Note: `DPCM.py` also automatically applies pre-emphasis and factory headroom capping on hot custom WAVs.)*
- **Example workflows**:
  - **Oxo Audio Editor** (all-in-one): set format to 32 kHz 24-bit, convert to mono, normalize to -3 dB, find/crossfade loop points, trim unused parts, set root key (Metadata), and save.
  - **Audacity + Endless WAV**: in Audacity, set project rate to 32 kHz, convert to mono, trim, normalize to -3 dB, and export as **WAV 24-bit PCM**; then in Endless WAV, find/crossfade loop points, set root key, enable **"Truncate at end"**, and save (preferences: *"Reduce chunks"* checked).
- **Limits**: max **992 KB** compressed per sample (~31 s at 32 kHz), ~**23 MB** total 24-bit WAV input, **255** multisamples (12-char names, max **16** samples per multisample).

### 2. Organize your versioned folder and SFZ files

Keep each iteration in its own folder under `input/` (`input/v1`, `input/v2`, ...) so you can easily compare loop points, EQ, or levels.

Example folder `input/v1/` with 3 custom samples:

```text
input/v1/
├── 001-Emu Atmos.sfz
├── 002-Emu Orch Low.sfz
├── 003-Emu Orch Up.sfz
├── emu_atmos_52.wav
├── emu_orch_lo_50.wav
└── emu_orch_up_74.wav
```

Each SFZ filename starts with a 4-character prefix (`001-`) followed by the wave name shown on the synth (up to **12 characters**).

**IMPORTANT**: Root key and loop points can come from **either** the WAV file or the `.sfz`. When a WAV contains embedded metadata, it **takes priority** over the `.sfz` for those 3 fields (`pitch_keycenter`, `loop_start`, and `loop_end`):

- **WAV with embedded metadata (`pitch_keycenter`, `loop_start`, and `loop_end`)**: Your `.sfz` only needs:

  **`001-Emu Atmos.sfz`**:
  ```sfz
  <region>
  sample=emu_atmos_52.wav
  lokey=0
  hikey=127
  ```

  **`002-Emu Orch Low.sfz`**:
  ```sfz
  <region>
  sample=emu_orch_lo_50.wav
  lokey=0
  hikey=127
  ```

  **`003-Emu Orch Up.sfz`**:
  ```sfz
  <region>
  sample=emu_orch_up_74.wav
  lokey=0
  hikey=127
  ```

- **WAV without embedded metadata**: set `pitch_keycenter`, `loop_mode`, `loop_start`, and `loop_end` in the `.sfz`:

  ```sfz
  <region>
  sample=emu_atmos_52.wav
  lokey=0
  hikey=127
  pitch_keycenter=52
  loop_mode=loop_continuous
  loop_start=16004
  loop_end=113227
  ```

> **Tip**: Run `runme.py` with `--dry-run` (`-n`) to see for each sample whether its root key and loop points were read from `[WAV metadata]` or `[SFZ]`.

**Multi-region example**:
```sfz
<region>
sample=arpstr841.wav
amplitude=85.039
lokey=0
hikey=54
pitch_keycenter=58
tune=10.938
loop_start=69
loop_end=29222
loop_type=alternate
loop_mode=loop_continuous

<region>
sample=arpstr842.wav
amplitude=90.551
lokey=55
hikey=60
pitch_keycenter=65
tune=8.984
loop_start=92
loop_end=20918
loop_type=alternate
loop_mode=loop_continuous
```

### 3. Build the ROM image

```bash
python3 runme.py -i input/v1 -o output/SRJV-v1 --dry-run # validate and encode samples without writing the output .bin
python3 runme.py -i input/v1 -o output/SRJV-v1 # build the ROM image
```

This builds `output/SRJV-v1.bin` (`output/` is created automatically if it does not exist).

CLI options:
- `-i`, `--input <dir>`: input folder containing your `.wav` and `.sfz` files
- `-o`, `--output <path>`: output `.bin` path (`.bin` extension is added automatically)
- `-n`, `--dry-run`: validate and encode samples without writing the final scrambled `.bin`
- `-v`, `--verbose`: print detailed DPCM encoding and DC-offset info
- `-p`, `--patches`: also import SysEx patch banks from `<input>/Patches/` (`80.syx`, `990.syx`, `2080.syx`)

### 4. Test and burn

- **Fast software test in JADE (JD-990 emulator)**: Copy your `.bin` into JADE's `roms/` folder. Make sure the filename contains `SRJV` or `SR-JV` (e.g. `SRJV-v1.bin`) so JADE recognizes it as an SR-JV80 expansion card.
- **Burn to hardware**: Flash `output/SRJV-v1.bin` onto your card with the Sector101 ROMulator and test on your JV-1080 and/or JD-990.

---

## Info

This toolkit should make it feasible to import custom samples into an SR-JV80 ROM image. To make full use of this, it's ideal you also have a way to burn the created images onto an SR-JV80 card. The recommendation is the ROMulator tool by Sector101:

https://www.sector101.co.uk/sr-jv-romulator.html

With enough further hacking, it is possible to load the imported multisamples as is into the RolandCloud VST's for testing.

In addition, experimental patch support is also included. As it is now, the format of the ROM suggests it usually has two different patch tables per card: what's seemingly required is the patch data that's directly compatible for, namely, the JV-80, the other known compatible patches being for the JV-2080 and, famously for SR-JV80-04, the JD-990. Currently the way patch importing works assumes any of these three models, though the creator does not guarantee the required SysEx for the JV-80 will be identical in the ROM due to inability to verify with such a synth.

UPDATE: 1/7/2023 Out of pressure for it, the creator also caved and included a wave extractor script that also puts in the effort of converting the tables into SFZ files. Use on official ROM's at your own risk: this is included solely in order to verify the data.

## Additional Notes About Sample Importing

1. Total filesize needs to conform to the size of the ROM image, meaning ideally your sample set should be 23 MB in 24-bit PCM audio or less. The remaining space is needed for the definition tables and headers.

2. Due to the ROM's being organized in 1 MB blocks, a single sample cannot be larger than exactly 992KB after compression.

3. All imported audio needs to be in mono with a bitrate of 24-bit, or 32-bit linear PCM (16-bit is supported but not recommended for quality reasons).

4. If you wish to have a reverse playback variation of a multisample without needing to import duplicate samples, make sure to have "REV" in the name of the alternate sfz file. Currently the way the script works is to import both versions at once and pick one as needed to avoid too much complexity.

5. There can be no more than 255 multisamples in a ROM, and each multisample is limited to 16 samples.

6. There is an optional "Brighten.py" script which can be used to fix higher frequencies of wav files in advance if you decide it sounds too muddy when imported. Resulting files will be placed in a "Brighter" subdirectory and must replace the original files in their original locations when ready.

7. If you're particularly technically savvy, an additional but optional step is to edit the headers of the included Template ROM. This will be necessary if you wish to import a recognizable card other than that ID.

8. If you wish to import patches as well, make sure there is a SysEx bank dump of JV-2080, JD-990, and/or JV-80 presets included. These dumps should be stored in the following path relative to the samples to import: `Patches/2080.syx` for JV-2080 patches, `Patches/80.syx` for JV-80 patches, and `Patches/990.syx` for JD-990 patches. Note that if you wish to import more patches than the user bank size of the model allows (64 for JV-80 and JD-990, 128 for JV-2080), you'll need to merge multiple SysEx files into one (the assumed maximum is 256).

## Footnotes

Credit goes to https://github.com/hackyourlife for the SR-JV80 Scrambling C code, and for the Java classes making it possible to feasibly encode in the FCE-DPCM format. Technically, said code was since converted into Python for the sake of portability, but credit is still due for using them as a basis.

Additional credit goes to https://archive.org/details/@jv80tinkerer for their jv80_wave_extractor script as a foundation for the new extractor script, even though some changes had to be made for a seamless process, particularly increasing the bit depth to 24-bit and avoiding duplicate samples to make reimporting easier.
