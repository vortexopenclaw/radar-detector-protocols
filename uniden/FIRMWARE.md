# Uniden R3 and R7 firmware files

What's inside the firmware `.bin` files for the Uniden R3 and R7, for developers who want to study or customize a detector they own. It covers the file layout, how to decode it, what each part controls, and how the detector behaves around updates and resets.

**You may not need this page.** To change settings the menu already has, use a [settings file](SETTINGS-FILE.md) instead. That's much safer.

!!! warning
    Loading modified firmware can leave a detector unusable. I haven't loaded a modified file of my own on a detector. Keep an untouched copy of the stock file, and don't change radar ranges on a detector you rely on.

The decoding method for the R7 was first published by [uniden-firmware-tool](https://github.com/AngeloD2022/uniden-firmware-tool) and the [Uniden R-series Firmware Toolkit](https://github.com/Ashwin-Iyer1/Uniden-Firmware-Decompilation-Tool). The toolkit goes much deeper on the R7, with editors for text, graphics, sounds, and cameras. This page adds the R3. No Uniden firmware is stored in this repo.

## Which detectors this works on

| Detector | Status |
|---|---|
| R3, original hardware | Decodes, Verified on stock files from UI firmware 126 to 166 |
| R7 | Decodes, Verified on stock files from UI firmware 122 to 153 |
| R3, newer hardware (from UI firmware 163) | Not readable. See [newer hardware](#newer-hardware) |
| R4w, R8w | Not readable, according to the toolkit above |
| R4, R8 | Not checked |

One R3 or R7 file holds firmware for several hardware versions. The detector's own menu shows its hardware revision: go to the firmware version screen and press Menu.

## File layout

All numbers are little endian. Verified on the stock files above.

| Offset | Size | What it is |
|---|---|---|
| 0 | 4 | Low 24 bits: UI length. Bit 24: a sound block is present |
| 4 | 4 | Radar (DSP) length |
| 8 | 4 | GPS length, 0 when there is none |
| 12 | 12 | Only with sound: `SNDD`, the number 12, then the sound length |

The blocks follow in this order: UI, radar, GPS, sound, cameras, then blocks for other hardware. Each block ends with `DRSW` and a three letter name.

| Name | What it is | Shift |
|---|---|---|
| `MAI` | UI: menus, text, graphics, alert logic, saved settings | 182 |
| `DSP` | Radar: which frequencies are scanned and how signals are detected | 184 |
| `SUB` | GPS | 183 |
| `SDB` | Voice and tones | not covered here |
| `GDB` | Camera database | 210 for the US and Canada one, `LRDB` |
| `STU`, `STD`, `STG`, `STS` | UI, radar, GPS, and sound for STM32 hardware | |
| `N2...`, `N3...`, `SUS`, `GAE` | Blocks for newer hardware | |

- **Code blocks** are padded to `(length // 512 + 1) * 512` bytes. A 2-byte word and the end marker follow. In that word, the low 10 bits are the version and the bits above are the model: 3 for the R3, 7 for the R7.
- **Later blocks** start with a 4-letter tag, the number 12, and a length.
- **The file ends** with `NMGF`, a 0, and a format number. Older files don't have it.
- **There is no checksum over the whole file.** Two stock files with the same firmware and different camera databases differ only in the camera blocks, Verified. Whether a detector checks a block some other way is open.

## Decoding

The blocks are scrambled, not encrypted. Take 4 bytes at a time:

1. Treat them as a 4 by 4 grid of 2-bit pairs, and swap rows and columns.
2. Subtract the block's shift from every byte.

To encode, add the shift and do the same swap again. Every UI, radar, and GPS block in the stock files comes back byte for byte, Verified.

```python
def swap(data):
    out = bytearray(len(data))
    for i in range(0, len(data), 4):
        for r in range(4):
            for c in range(4):
                out[i + r] |= (data[i + c] >> 2 * r & 3) << 2 * c
    return bytes(out)

def decode(data, shift): return bytes((b - shift) & 255 for b in swap(data))
def encode(data, shift): return swap(bytes((b + shift) & 255 for b in data))
```

[`clients/uniden/firmware_file.py`](https://github.com/vortexopenclaw/radar-detector-protocols/blob/main/clients/uniden/firmware_file.py) lists the blocks in a file, writes out the decoded ones, and reads the camera database:

```sh
python clients/uniden/firmware_file.py R3_firmware.bin decoded/
```

The result is ARM Cortex-M Thumb code that starts at address 0, with the usual table of start addresses first. Load it in Ghidra as `ARM:LE:32:Cortex` with a base of 0.

## What you can change, and where

| You want to change | Where it lives | Notes |
|---|---|---|
| A setting the menu has | Settings file | No firmware needed. [R3 map](SETTINGS-FILE.md#settings-map-r3), [R7 map](SETTINGS-FILE.md#settings-map-r7) |
| Cameras | `GDB` | Plain records, below. Editing one can't affect the radar code |
| Menu and screen text | `MAI` | Plain text that ends in a zero byte. New text has to fit in the same space |
| Logo, icons, fonts | `MAI` | Plain bitmaps. Offsets for the R7 are in the toolkit, Inferred |
| Factory defaults | `MAI` | Set by code, not by a table. They only apply when a reset runs, Inferred |
| Alert and mute behavior | `MAI` | Code changes |
| Radar ranges | `DSP` | A table, below. Untested here, and easy to break detection with |

Offsets move between firmware versions, so find things by content, not by a fixed address.

### Camera records

Each record is 16 bytes once decoded. Verified by reading the stock databases, except where marked.

| Offset | Type | What it is |
|---|---|---|
| 0 | float | Latitude |
| 4 | float | Longitude |
| 8 | byte | 1 speed camera, 2 red light camera |
| 9 | byte | Speed limit, 0 for none |
| 10 | byte | 1 one way, 2 both ways, Inferred |
| 11 | byte | Category, 1 or 2, meaning open |
| 12 | 2 bytes | Direction of travel in degrees. 360 means any direction, Inferred |
| 14 | 2 bytes | Always `FF FF` |

- Records are sorted by latitude, highest first. Keep that order.
- `FF` fills the rest of the block.
- The last 12 bytes are the record count (scrambled, same shift), the date as a plain number like 20260101, and `LRDB`.
- The R3 and R7 files with the same database date carry the same camera block.

### Radar ranges

The radar block has a table of 16-byte records: a type, the low and high frequency in kHz, and a tuner value. The types seen are 1 for X band, 2 and 7 for K band, and 3, 4, and 6 for Ka band. All of these are 4-byte numbers.

- R3 UI firmware 159, 165, and 166 have the same 23 ranges, including one for each of the 10 Ka segments.
- R7 UI firmware 153 has 30 ranges, including some that start at 23.899 GHz for K Extended.
- Leave the type and tuner value alone. The scan code depends on them, Inferred.
- More than one mode can share a record, so one edit can affect several modes, Inferred.

## Settings, resets, and updates

- **A factory reset doesn't clear everything.** On an R7 with UI firmware 153, saved User K block ranges and Memory Quota were still there, Verified. Set them yourself if you need a known starting point.
- **Saved settings win over new defaults.** Changing a default in the firmware does nothing until a reset, Inferred.
- **Third-party firmware can use a different settings layout.** Don't store a stock settings file to a detector running it.
- **Going back to stock works.** An R7 took stock UI firmware 153 over a third-party build with Recovery Mode checked in Uniden's software, Verified. Reset it afterward.
- **Order of an update:** UI, radar, GPS, sound, cameras, Verified. A full update takes about 5 minutes on an R3 and 8 on an R7.
- **"Model not found !"** means the software couldn't read the detector's model. It can appear on the first try, and trying again works, Verified.

## Newer hardware

The `N2U`, `N3D`, and `N3G` blocks in R3 files from UI firmware 163 don't decode this way. Identical 16-byte chunks repeat in their padding, which suggests a real block cipher, Inferred. That key isn't known, and this repo won't publish it.

Because of this, tools built for the original R3 don't work on newer R3s.
