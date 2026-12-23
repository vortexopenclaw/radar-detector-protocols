# Uniden R8W settings file (.bin)

Uniden's update software for computers can save a detector's settings to a small `.bin` file and load them back. This isn't Bluetooth, but it holds the same settings as the [Bluetooth settings table](PROTOCOL.md#settings) in a different, packed layout. This page covers the R8W with UI firmware 144, and lists what is [different on the R8](#r8-differences-verified-r8-ui-firmware-145). The layout is not the same on every model, so don't use this map on another one.

Each fact is tagged **Verified** (seen working on a real detector), **Inferred** (from patterns, not yet confirmed), or **Documented by the manufacturer**. A heading tagged Verified covers everything under it. Things I don't know yet are in [Open questions](../OPEN-QUESTIONS.md).

Machine-readable map: [`settings-file.yaml`](settings-file.yaml). Reference code: [`settings_file.py`](../clients/uniden/settings_file.py), which reads a file and builds a changed one. Test vector: [`uniden-settings-file.yaml`](../test-vectors/uniden-settings-file.yaml).

```mermaid
flowchart LR
  A[Read settings from the detector] --> B[Save the .bin file]
  B --> C[Change masked bits only]
  C --> D[Open the file and store it to the detector]
  D --> E[Read back and compare]
```

## Before you write a file

- Files made by the official software load onto the detector and read back the same, except the six bytes under [Quirks](#quirks-verified-r8w). Verified.
- A file built by the reference code from factory defaults, with 118 settings applied, also loads through the official software and reads back byte for byte. Verified on the R8W with UI firmware 144.
- Settings change how the detector warns you. Save your own settings first, and read the detector back after every store.
- Start from a file saved by the same model and firmware. Change only the masked bits and leave every other byte as you found it.
- Don't write a value that isn't listed. Some menus have more values than are listed here.

## Connecting over USB (Verified, R8W)

- The computer can only talk to the R8W while the detector is powered off. Plug in USB with the detector off.
- While USB is connected, the detector won't turn on, so USB and Bluetooth can't be used at the same time. Unplug USB, then cycle the power.

## File layout (Verified, R8W)

278 bytes. Numbers are little-endian. Offsets count from the start of the file.

| Offset | Length | Field | Value |
|---|---|---|---|
| `0x00` | 4 | start marker | `USET` |
| `0x04` | 4 | header length | `0C 00 00 00`, 12 |
| `0x08` | 4 | payload length | `01 01 00 00`, 257 |
| `0x0C` | 257 | payload | the settings, `0x0C` to `0x10C` |
| `0x10D` | 1 | UI firmware | `90`, 144 |
| `0x10E` | 1 | model code | `70` on the R8W. See [Model code](#model-code-verified-r8w-r8-r4w) |
| `0x10F` | 7 | end marker | `USERSET` |

No checksum has turned up. Files with different settings from the same firmware end in the same bytes.

Example, factory defaults, first 32 bytes:

```text
55 53 45 54 0C 00 00 00 01 01 00 00 00 01 FF FF 84 E0 A0 60 54 AF FE 37 00 E7 7F 0A EF 43 12 63
55 53 45 54                                      USET
            0C 00 00 00                          header length 12
                        01 01 00 00              payload length 257
                                    00 01 FF FF  payload starts
```

### Model code (Verified, R8W, R8, R4W)

The byte before the end marker is different on each model and stays the same when the settings or the firmware change.

| Model | Code | Firmware seen | Seen in |
|---|---|---|---|
| R8W | `70` | 142, 144 | read from a detector |
| R8 | `48` | 144, 145 | read from a detector |
| R4W | `60` | 122, 127, 129 | read from a detector |
| R4 | `38` | 142 | one pair of saved files. Inferred |
| R7 | `1C` | 153 | one pair of saved files. Inferred |

It is always the byte right after the firmware number and right before `USERSET`, so its offset depends on the file length. No pattern in the numbers has turned up. What the software does with a file from another model hasn't been tested, so check this byte yourself before you load a file.

### Other models (Inferred)

R4, R4W, and R7 files use the same markers and header, with the firmware number in the same place before the end marker. The payload is 257 bytes on the R7. It is 81 bytes on the R4 and on the R4W with firmware 127 and 129, and 65 bytes on an R4W file from firmware 122, so the size can change between firmware versions. The settings inside those files aren't mapped here.

## K and Ka blocks (Verified, R8W)

Every block is a packed little-endian record with a frequency range, a direction, and a level.

| Block | Offsets |
|---|---|
| User K Block1 to 5 | `0x30`, `0x34`, `0x38`, `0x3C`, `0x40` |
| K Block1 to 3 | `0x44`, `0x48`, `0x4C` |
| Ka Block1 and 2 | `0x58`, `0x60` |

K record, one 32-bit number:

| Bits | Field | Meaning |
|---|---|---|
| 0 to 8 | maximum | MHz above 23900 |
| 9 to 17 | minimum | MHz above 23900 |
| 18 to 25 | level | see below |
| 26 to 27 | direction | 0 Front, 1 Rear, 2 Side |
| 28 to 30 | mode | 0 use the level, 1 Weak, 2 Max, 3 Mute, 7 Off |
| 31 | unknown | set on some blocks and not others. Keep it as you found it |

Ka record, two 32-bit numbers:

| Bits | Field | Meaning |
|---|---|---|
| first, 0 to 11 | maximum | MHz above 33399 |
| first, 12 to 23 | minimum | MHz above 33399 |
| first, 24 to 31 | level | see below |
| second, 26 to 27 | direction | 0 Front, 1 Rear, 2 Side |
| second, 28 to 30 | mode | 0 use the level, 1 Weak, 3 Mute, 4 `-P`, 7 Off |

Levels: 0.5 = 50, 1.0 = 57, 1.5 = 64, 2.0 = 71, 2.5 = 77, 3.0 = 84, 3.5 = 91, 4.0 = 99, 4.5 = 105, 5.0 = 111, 5.5 = 117, 6.0 = 123, 6.5 = 129, 7.0 = 136, 7.5 = 142, 8.0 = 255. When the mode isn't 0, the software ignores the level byte and leaves an old value there. On the Ka blocks, only levels 2.0 to 3.5 have been seen.

Example, K Block1 at `0x44`:

```text
3F 45 6E 09     0x096E453F
                maximum 319, 24219 MHz
                minimum 290, 24190 MHz
                level 91, Level 3.5
                direction 2, Side
                mode 0
```

## Settings map (Verified, R8W)

134 settings are mapped, counting the block fields above. Names are the ones the official software shows. A value is the byte with its mask applied, not shifted. No two settings share a bit.

### User Preference

| Setting | Byte | Mask | Values |
|---|---|---|---|
| Menu Mode | `0x20` | `0x80` | Basic `00`, Expert `80` |
| Detection Mode | `0x2A` | `0x03` | City `00`, Highway `01`, Advanced `02`, Auto City `03` |
| BT/WIFI | `0x25` | `0x80` | Off `00`, On `80` |
| Auto Mute Memory On/Off | `0x22` | `0x20` | Off `00`, On `20` |
| Backlight Enable | `0x15` | `0x04` | Off `00`, On `04` |
| GMT | `0x10` | `0x0F` | -12 `00`, -11 `01`, -10 `02`, -9 `03`, -8 `04`, -7 `05`, -6 `06`, -5 `07`, -4 `08`, -3 `09`, -2 `0A`, -1 `0B`. More values exist |
| DST | `0x12` | `0x20` | Off `20`, On `00` |
| Low Battery Warning | `0x15` | `0x02` | Off `02`, On `00` |
| Vehicle Battery Saver | `0x13` | `0x40` | Off `40`, On `00` |
| Self Test | `0x15` | `0x01` | Off `00`, On `01` |
| Memory Quota | `0x10C` | `0x0F` | 1750/250 `01`, 1700/300 `02`, 1650/350 `03`, 1600/400 `04`, 1550/450 `05`, 1500/500 `06`, 1450/550 `07`, 1400/600 `08`. More values exist |

### Band Setting

| Setting | Byte | Mask | Values |
|---|---|---|---|
| X Sensitive | `0x1A` | `0x38` | 30% `00`, 40% `08`, 50% `10`, 60% `18`, 70% `20`, 80% `28`, 90% `30`, 100% `38` |
| K Sensitive | `0x1A` | `0x07` | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07` |
| Ka Sensitive | `0x19` | `0x07` | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07`. More values exist |
| Auto City Speed | `0x2A` | `0xF0` | 15mph `30`, 20mph `40`, 25mph `50`, 30mph `60`, 35mph `70`, 40mph `80`, 45mph `90`, 50mph `A0`, 55mph `B0`, 60mph `C0`. More values exist |
| Rear K Attenuation | `0x25` | `0x0F` | 30% `01`, 40% `02`, 50% `03`, 60% `04`, 70% `05`, 80% `06`, 90% `07`, 100% `08` |
| Rear Ka Attenuation | `0x53` | `0xF0` | 30% `10`, 40% `20`, 50% `30`, 60% `40`, 70% `50`, 80% `60`, 90% `70`, 100% `80`. More values exist |
| Rear X Attenuation | `0x53` | `0x0F` | 30% `01`, 40% `02`, 50% `03`, 60% `04`, 70% `05`, 80% `06`, 90% `07`, 100% `08` |
| X Band On/Off | `0x16` | `0x20` | Off `20`, On `00` |
| K Band On/Off | `0x16` | `0x10` | Off `00`, On `10` |
| Ka Band On/Off | `0x16` | `0x08` | Off `00`, On `08` |
| Laser On/Off | `0x16` | `0x04` | Off `00`, On `04` |
| Laser Gun ID On/Off | `0x2E` | `0x01` | Off `00`, On `01` |
| Laser Gun ID Voice On/Off | `0x51` | `0x80` | Off `00`, On `80` |
| K POP On/Off | `0x13` | `0x20` | Off `20`, On `00` |
| MRCD/T On/Off | `0x1A` | `0x80` | Off `00`, On `80` |
| Gatso RT3/4 On/Off | `0x29` | `0x01` | Off `01`, On `00` |
| Ka POP On/Off | `0x16` | `0x02` | Off `02`, On `00` |
| K Filter | `0x25` | `0x20` | Off `00`, On `20` |
| Ka Filter | `0x16` | `0x80` | Off `80`, On `00` |
| TSF | `0x17` | `0x01` | Off `01`, On `00` |
| K Narrow/Wide/Extended | `0x22` | `0xC0` | Narrow `00`, Wide `40`, Extended `80` |
| Ka Narrow/Wide/Segmentation | `0x17` | `0x60` | Narrow `20`, Wide `00`, Segmentation `40` |
| Ka Seg1 33.399 GHz to 33.705 GHz | `0x18` | `0x01` | Off `01`, On `00` |
| Ka Seg2 33.705 GHz to 33.903 GHz | `0x18` | `0x02` | Off `02`, On `00` |
| Ka Seg3 33.903 GHz to 34.191 GHz | `0x18` | `0x04` | Off `04`, On `00` |
| Ka Seg4 34.191 GHz to 34.587 GHz | `0x18` | `0x08` | Off `08`, On `00` |
| Ka Seg5 34.587 GHz to 34.803 GHz | `0x18` | `0x10` | Off `10`, On `00` |
| Ka Seg6 34.803 GHz to 35.163 GHz | `0x18` | `0x20` | Off `20`, On `00` |
| Ka Seg7 35.163 GHz to 35.379 GHz | `0x18` | `0x40` | Off `40`, On `00` |
| Ka Seg8 35.379 GHz to 35.613 GHz | `0x18` | `0x80` | Off `80`, On `00` |
| Ka Seg9 35.613 GHz to 35.701 GHz | `0x19` | `0x08` | Off `08`, On `00` |
| Priority | `0x1B` | `0x18` | Signal `00`, MRCD Ka `08`, Ka MRCD `10` |
| Mute Memory Band Option | `0x1B` | `0x40` | X K `00`, X K Ka `40` |
| Auto Mute Memory Band Option | `0x21` | `0x80` | X K `00`, X K Ka `80` |
| Rear K Band Mute | `0x24` | `0x01` | Off `01`, On `00` |
| Quiet Ride MRCD/T On/Off | `0x20` | `0x40` | Off `40`, On `00` |

### GPS

| Setting | Byte | Mask | Values |
|---|---|---|---|
| GPS On/Off | `0x15` | `0x80` | Off `00`, On `80` |
| Speed Camera Off/On | `0x11` | `0x40` | Off `00`, On `40` |
| Speed Camera Alert Range | `0x24` | `0xE0` | Auto `00`, 1000ft `20`, 2000ft `40`, 2500ft `60`, 3000ft `80` |
| Red Light Camera On/Off | `0x11` | `0x20` | Off `00`, On `20` |
| Red Light Camera Quiet Ride | `0x13` | `0x1F` | Off `00`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11` |
| POI PassChime | `0x29` | `0x08` | Off `00`, On `08` |
| Quiet Ride | `0x12` | `0x0F` | Off `00`, 5mph `01`, 10mph `02`, 15mph `03`, 20mph `04`, 25mph `05`, 30mph `06`, 35mph `07`, 40mph `08`, 45mph `09`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`. More values exist |
| Limit Speed | `0x11` | `0x1F` | 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11`, 90mph `12`, 95mph `13`, 100mph `14`, Off `00`. More values exist |

### Sound

| Setting | Byte | Mask | Values |
|---|---|---|---|
| Voice On/Off | `0x16` | `0x40` | Off `00`, On `40` |
| Ka Frequency Voice | `0x1B` | `0x20` | Off `00`, On `20` |
| X Band Alert Tone | `0x1E` | `0xF0` | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`. More values exist |
| K Band Alert Tone | `0x1E` | `0x0F` | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`. More values exist |
| K Band Bogey Tone | `0x2F` | `0x07` | Off `06`, Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05` |
| K Band Bogey Level | `0x2C` | `0x0F` | Level 1 `01`, Level 2 `02`, Level 3 `03`, Level 4 `04`, Level 5 `05`, Level 6 `06`, Level 7 `07`, Level 8 `08` |
| MRCD Alert Tone | `0x23` | `0x0F` | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Gatso RT3/4 Alert Tone | `0x29` | `0xF0` | Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`, Tone 12 `C0`. More values exist |
| Ka Band Alert Tone | `0x1D` | `0x0F` | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`. More values exist |
| Ka Band Bogey Tone | `0x23` | `0x70` | Off `60`, Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50` |
| Laser Alert Tone | `0x1D` | `0xF0` | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`. More values exist |
| Auto Mute Alert Level | `0x15`, `0x2C` | `0x08`, `0xF0` | Off `00 00`, Level 1 `08 10`, Level 2 `08 20`, Level 3 `08 30`, Level 4 `08 40`, Level 5 `08 50`, Level 6 `08 60`, Level 7 `08 70`, Level 8 `08 80` |
| Auto Mute Volume | `0x1B` | `0x07` | Volume 0 `00`, Volume 1 `01`, Volume 2 `02`, Volume 3 `03`, Volume 4 `04`, Volume 5 `05`, Volume 6 `06`, Volume 7 `07` |
| Alert Temporary Volume | `0x2F` | `0x40` | Off `40`, On `00` |
| Quiet Ride Volume | `0x24` | `0x0E` | Volume 0 `00`, Volume 1 `02`, Volume 2 `04`, Volume 3 `06`, Volume 4 `08`, Volume 5 `0A`, Volume 6 `0C`, Volume 7 `0E`. More values exist |
| Main Volume | `0x14` | `0x0F` | Volume 0 `00`, Volume 1 `01`, Volume 2 `02`, Volume 3 `03`, Volume 4 `04`, Volume 5 `05`, Volume 6 `06`, Volume 7 `07`, Volume 8 `08`. More values exist |

### Display

| Setting | Byte | Mask | Values |
|---|---|---|---|
| All Threat Display | `0x17` | `0x02` | Off `02`, On `00` |
| Background Color | `0x17` | `0x1C` | Blue `00`, Amber `04`, Green `08`, Pink `0C`, Gray `10`, Red `14`, White `18`, Violet `1C` |
| X Band Arrow Color | `0x21` | `0x07` | Violet `06`, White `05`, Yellow `04`, Orange `03`, Green `02`, Blue `01`, Red `00` |
| K Band Arrow Color | `0x21` | `0x38` | Violet `30`, White `28`, Yellow `20`, Orange `18`, Green `10`, Blue `08`, Red `00` |
| MRCD/T Arrow Color | `0x20` | `0x07` | Violet `06`, White `05`, Yellow `04`, Orange `03`, Green `02`, Blue `01`, Red `00` |
| GATSO RT/3/4 Arrow Color | `0x28` | `0x70` | Violet `60`, White `50`, Yellow `40`, Orange `30`, Green `20`, Blue `10`, Red `00` |
| Ka Band Arrow Color | `0x20` | `0x38` | Violet `30`, White `28`, Yellow `20`, Orange `18`, Green `10`, Blue `08`, Red `00` |
| X Band Color | `0x27` | `0x07` | White `07`, Yellow `06`, Orange `05`, Green `04`, Blue `03`, Red `02`, Arrow `01`, Signal `00`. More values exist |
| K Band Color | `0x27` | `0x70` | White `70`, Yellow `60`, Orange `50`, Green `40`, Blue `30`, Red `20`, Arrow `10`, Signal `00`. More values exist |
| MRCD/T Color | `0x26` | `0x07` | White `07`, Yellow `06`, Orange `05`, Green `04`, Blue `03`, Red `02`, Arrow `01`, Signal `00`. More values exist |
| Gatso RT3/4 Color | `0x28` | `0x07` | White `07`, Yellow `06`, Orange `05`, Green `04`, Blue `03`, Red `02`, Arrow `01`, Signal `00`. More values exist |
| Ka Band Color | `0x26` | `0x70` | White `70`, Yellow `60`, Orange `50`, Green `40`, Blue `30`, Red `20`, Arrow `10`, Signal `00`. More values exist |
| Main Display | `0x2F` | `0x18` | Mode `08`, Scan `00`, Time `10` |
| Scan Icon | `0x25` | `0x10` | Off `10`, On `00` |
| Left Display | `0x10` | `0xE0` | Elevation `20`, Voltage `40`, Compass `60`, Speed `80`, Speed + Compass `A0` |
| Alert Display | `0x2A` | `0x0C` | Type 1 `04`, Type 2 `00`, Type 3 `08` |
| Dark mode Brightness | `0x22` | `0x07` | Bright `04`, Dim `03`, Dimmer `02` |
| Auto Dim Mode | `0x1F` | `0x40` | Time `00`, Sensor `40` |
| Auto Dim Set Bright Time | `0x2B` | `0x0F` | 5:30am `00`, 5:45am `01`, 6:00am `02`, 6:15am `03`, 6:30am `04`, 6:45am `05`, 7:00am `06`, 7:15am `07`, 7:30am `08` |
| Auto Dim Set Bright Brightness | `0x1F` | `0x38` | Bright `20`, Dim `18`, Dimmer `10` |
| Auto Dim Set Dim Time | `0x2B` | `0xF0` | 5:00pm `00`, 5:15pm `10`, 5:30pm `20`, 5:45pm `30`, 6:00pm `40`, 6:15pm `50`, 6:30pm `60`, 6:45pm `70`, 7:00pm `80`, 7:15pm `90`, 7:30pm `A0`, 7:45pm `B0`. More values exist |
| Auto Dim Set Dim Brightness | `0x1F` | `0x07` | Bright `04`, Dim `03`, Dimmer `02`, Dark `01`, Off `00` |
| Main Dim | `0x14` | `0x70` | Auto `50`, Bright `40`, Dim `30`, Dimmer `20`, Dark `10`, Off `00` |

Not mapped yet: Speed Unit. See [Speed Unit and km/h values](#speed-unit-and-kmh-values-verified-on-the-r8-inferred-on-the-r8w).

## R8 differences (Verified, R8, UI firmware 145)

The R8 file has the same length and the same 135 settings in the same order. The model byte at `0x10E` is `48`. In 15 test files that cycled the settings through their known values, everything in the settings map above gave the same result on the R8 except these:

| Setting | Byte | Mask | Values on the R8 |
|---|---|---|---|
| Auto Mute Alert Level | `0x15`, `0x52` | `0x08`, `0x1E` | Off `00 00`, Level 1 `08 02`, Level 2 `08 04`, Level 3 `08 06`, Level 4 `08 08`, Level 5 `08 0A` |
| Alert Temporary Volume | `0x52` | `0x01` | On `00`, Off `01` |
| K Band Bogey Level | `0x2C` | `0x0F` | Level 1 to 5 only, `01` to `05`. The detector lowers a higher value |
| Alert Display | `0x2A` | `0x0C` | Type 1 `04`, Type 2 `00`. The detector changes Type 3 to Type 2 |
| X Band, MRCD/T, and Gatso RT3/4 Color | `0x27`, `0x26`, `0x28` | `0x07` | Signal 0, Red 1, Blue 2, Green 3, Orange 4, Yellow 5, White 6, Violet 7 |
| K Band and Ka Band Color | `0x27`, `0x26` | `0x70` | the same numbers, times 16 |
| Gatso RT3/4 On/Off, Scan Icon | `0x29`, `0x25` | `0x01`, `0x10` | same as the R8W: On `00`, Off is the set bit. The official software (v2.27) shows both the wrong way round on the R8. With the bits set, the software says On and the detector's own menu says Off |

- K block levels use the same numbers as the R8W. The software offers 0.5 to 5.0 on the R8.
- The factory default for Auto Mute Alert Level is 8, read from the detector's own menu. The software only offers Off and 1 to 5 on the R8, so after a factory reset it shows a blank and refuses to save a file until a level is picked. Levels 6 to 8 aren't mapped.
- Files built with these differences load through the official software and read back byte for byte.

### Speed Unit and km/h values (Verified on the R8. Inferred on the R8W)

Speed Unit is byte `0x12`, mask `0x80`: mph `80`, km/h `00`. The speed settings keep their bytes and masks. In km/h they hold the speed divided by 10:

| Setting | Byte | Mask | km/h values |
|---|---|---|---|
| Auto City Speed | `0x2A` | `0xF0` | 10 to 100 km/h, `10` to `A0` |
| Red Light Camera Quiet Ride | `0x13` | `0x1F` | Off `00`, 80 to 140 km/h, `08` to `0E` |
| Quiet Ride | `0x12` | `0x0F` | Off `00`, 10 to 140 km/h, `01` to `0E` |
| Limit Speed | `0x11` | `0x1F` | Off `00`, 130 km/h `0D`, 160 km/h `10`. More values exist |
| Speed Camera Alert Range | `0x24` | `0xE0` | Auto `00`, 300 m `20`, 600 m `40`, 760 m `60`, 900 m `80` |

## Quirks (Verified, R8W)

- Changing Speed Unit to km/h in the software empties every speed setting, and it won't save until they are filled in. Change the speed settings together with the unit.
- A store sometimes fails with a message. After a failed store, open the file again before you retry. A retry without that reported success but left the detector's old settings in place.
- Bytes `0x1C`, `0x2D`, `0x50`, `0x52`, `0x56`, and `0x57` can change after a factory reset, but opening a file doesn't change them. The software keeps the detector's own values. What they hold is open.
