# Uniden R series settings files (.bin)

Uniden's R Series Tool, the update software for computers, can save a detector's settings to a small `.bin` file and load them back. This isn't Bluetooth, but the file holds the same settings as the [Bluetooth settings table](PROTOCOL.md#settings) in a different, packed layout.

Every model seen so far uses the same kind of file: the same markers, the same header, and the same kind of packed K and Ka block records. **Where each setting sits inside the file depends on the model, and sometimes on the firmware.** So this page starts with what is shared, then has a section for each model that has been mapped.

Each fact is tagged **Verified** (seen working on a real detector), **Inferred** (from patterns, not yet confirmed), or **Documented by the manufacturer**. A heading tagged Verified covers everything under it. Things I don't know yet are in [Open questions](../OPEN-QUESTIONS.md).

## Models

| Model | Model code | File size | Firmware seen | Settings map |
|---|---|---|---|---|
| R8w | `70` | 278 | 142, 144 | [Verified on 144](#settings-map-r8w-and-r8), all 135 settings |
| R8 | `48` | 278 | 144, 145 | [Verified on 145](#settings-map-r8w-and-r8), same map as the R8w with [these differences](#r8-differences-verified-r8-ui-firmware-145) |
| R4w | `60` | 102, or 86 on firmware 122 | 122, 127, 129 | [Verified on 129](#settings-map-r4w-and-r4), all 116 settings, its own layout |
| R4 | `38` | 102 | 142, 143 | [Verified on 143](#settings-map-r4w-and-r4), the same map as the R4w |
| R7 | `1C` | 278 | 153 | [Verified on 153](#settings-map-r7), all 120 settings, its own layout |
| R3 | `0C` | 49 | 166 | [Verified on 166](#settings-map-r3), all 69 settings, its own layout |

Machine-readable map: [`settings-file.yaml`](settings-file.yaml). Reference code: [`settings_file.py`](../clients/uniden/settings_file.py), which reads a file and builds a changed one. Test vector: [`uniden-settings-file.yaml`](../test-vectors/uniden-settings-file.yaml). These three cover the R8w only for now, and the code refuses files from other models.

```mermaid
flowchart LR
  A[Read settings from the detector] --> B[Save the .bin file]
  B --> C[Check the model code]
  C --> D[Change masked bits only]
  D --> E[Open the file and store it to the detector]
  E --> F[Read back and compare]
```

The R9 and R9w don't support these settings files.

## Before you write a file

- Check the [model code](#model-code-verified-r8w-r8-r7-r4w-r4-r3) and the firmware number first. Don't use one model's map or file on another model, even when the file size matches. The R8, R8w, and R7 files are the same size and still store some settings differently.
- Start from a file saved by the same model and firmware. Change only the masked bits and leave every other byte as you found it.
- Don't write a value that isn't listed. Some menus have more values than are listed here.
- Settings change how the detector warns you. Save your own settings first, and read the detector back after every store.
- Files built from these maps load through the official software and read back byte for byte. Verified on the R8w with UI firmware 144, the R8 with UI firmware 145, the R4w with UI firmware 129, the R4 with UI firmware 143, the R3 with UI firmware 166, and the R7 with UI firmware 153.

## Connecting over USB (Verified, R8w, R8, R7, R4w, R4, R3)

- The computer can only talk to the detector while it is powered off. Plug in USB with the detector off. The R8 failed to load with its power on.
- While USB is connected, the detector won't turn on, so USB and Bluetooth can't be used at the same time. Unplug USB, then cycle the power. Verified on the R8w.

## File layout (Verified, R8w, R8, R7, R4w, R4, R3)

Numbers are little-endian. Offsets count from the start of the file, or from the end where that is noted, because the length depends on the model.

| Offset | Length | Field | Value |
|---|---|---|---|
| `0x00` | 4 | start marker | `USET` |
| `0x04` | 4 | header length | `0C 00 00 00`, 12 on every model |
| `0x08` | 4 | payload length | file size minus 21 |
| `0x0C` | varies | payload | the settings |
| 9 from the end | 1 | UI firmware | `90` is 144, shown as 1.44 |
| 8 from the end | 1 | model code | see [Models](#models) |
| 7 from the end | 7 | end marker | `USERSET` |

| Payload length | Models |
|---|---|
| 257 | R8w, R8, and R7 |
| 81 | R4w on firmware 127 and 129, and R4 on 142 and 143 |
| 65 | R4w on firmware 122 |
| 28 | R3 on firmware 166 |

The R4w's file grew between firmware versions, so check the length too, not just the model.

No checksum has turned up. Files with different settings from the same model and firmware end in the same bytes.

Example, R8w factory defaults, the first 32 bytes and the end:

```text
55 53 45 54 0C 00 00 00 01 01 00 00 00 01 FF FF 84 E0 A0 60 54 AF FE 37 00 E7 7F 0A EF 43 12 63
55 53 45 54                                      USET
            0C 00 00 00                          header length 12
                        01 01 00 00              payload length 257
                                    00 01 FF FF  payload starts

90 70 55 53 45 52 53 45 54
90                                               UI firmware 144
   70                                            model code, R8w
      55 53 45 52 53 45 54                       USERSET
```

### Model code (Verified, R8w, R8, R7, R4w, R4, R3)

The byte before the end marker is different on each model and stays the same when the settings or the firmware change. No pattern in the numbers has turned up. What the software does with a file from another model hasn't been tested, so check this byte yourself before you load a file.

## K and Ka blocks

Every block is a packed little-endian record with a frequency range, a level, and a mode. The fields are the same on every mapped model except the R3, which has no records (see [its map](#settings-map-r3)). The offsets and the level numbers are not, and the two halves of a Ka record are in the opposite order on the R4w and R4.

| Block | R8w, R8, and R7 (Verified) | R4w and R4 (Verified) |
|---|---|---|
| User K Block1 to 5 | `0x30`, `0x34`, `0x38`, `0x3C`, `0x40` | `0x2C`, `0x30`, `0x34`, `0x38`, `0x3C` |
| K Block1 to 3 | `0x44`, `0x48`, `0x4C` | `0x40`, `0x44`, `0x48` |
| Ka Block1 and 2, range and level | `0x58`, `0x60`. The R7 has no Ka blocks | `0x50`, `0x58` |
| Ka Block1 and 2, mode | `0x5C`, `0x64` | `0x4C`, `0x54`, before the range |

K record, one 32-bit number:

| Bits | Field | Meaning |
|---|---|---|
| 0 to 8 | maximum | MHz above 23900 |
| 9 to 17 | minimum | MHz above 23900 |
| 18 to 25 | level | see below |
| 26 to 27 | direction | 0 Front, 1 Rear, 2 Side |
| 28 to 30 | mode | 0 use the level, 1 Weak, 2 Max, 3 Mute, 7 Off |
| 31 | unknown | set on some blocks and not others. Keep it as you found it |

Ka record, two 32-bit numbers. On the R4w and R4 the second one comes first:

| Bits | Field | Meaning |
|---|---|---|
| first, 0 to 11 | maximum | MHz above 33399 |
| first, 12 to 23 | minimum | MHz above 33399 |
| first, 24 to 31 | level | see below |
| second, 26 to 27 | direction | 0 Front, 1 Rear, 2 Side |
| second, 28 to 30 | mode | 0 use the level, 1 Weak, 3 Mute, 4 `-P`, 7 Off |

The software has no direction setting on the R4w and R4.

Levels on the R8w and R8: 0.5 = 50, 1.0 = 57, 1.5 = 64, 2.0 = 71, 2.5 = 77, 3.0 = 84, 3.5 = 91, 4.0 = 99, 4.5 = 105, 5.0 = 111, 5.5 = 117, 6.0 = 123, 6.5 = 129, 7.0 = 136, 7.5 = 142, 8.0 = 255. The R8's software offers 0.5 to 5.0. When the mode isn't 0, the software ignores the level byte and leaves an old value there. On the Ka blocks, only levels 2.0 to 3.5 have been seen.

Levels on the R7: 0.5 = 76, 1.0 = 82, 1.5 = 88, 2.0 = 94, 2.5 = 99, 3.0 = 104, 3.5 = 109, 4.0 = 115, 4.5 = 121, 5.0 = 128, 5.5 = 133, 6.0 = 138, 6.5 = 145, 7.0 = 152, 7.5 = 159, 8.0 = 255.

Levels on the R4w and R4: 0.5 = 46, 1.0 = 55, 1.5 = 64, 2.0 = 74, 2.5 = 84, 3.0 = 95, 3.5 = 106, 4.0 = 117, 4.5 = 128, 5.0 = 255. The Ka blocks use the same numbers and stop at 3.5. Verified.

Example, K Block1 at `0x44` on the R8w:

```text
3F 45 6E 09     0x096E453F
                maximum 319, 24219 MHz
                minimum 290, 24190 MHz
                level 91, Level 3.5
                direction 2, Side
                mode 0
```

## Settings map: R8w and R8

135 settings are mapped, counting the block fields above. Names are the ones the official software shows. A value is the byte with its mask applied, not shifted. No two settings share a bit. Verified on the R8w with UI firmware 144. The R8 uses the same map except for the [differences below](#r8-differences-verified-r8-ui-firmware-145).

### User Preference

| Setting | Byte | Mask | Values |
|---|---|---|---|
| Menu Mode | `0x20` | `0x80` | Basic `00`, Expert `80` |
| Detection Mode | `0x2A` | `0x03` | City `00`, Highway `01`, Advanced `02`, Auto City `03` |
| BT/WIFI | `0x25` | `0x80` | Off `00`, On `80` |
| Auto Mute Memory On/Off | `0x22` | `0x20` | Off `00`, On `20` |
| Speed Unit | `0x12` | `0x80` | mph `80`, km/h `00` |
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

For the speed settings in km/h, see [Speed Unit and km/h values](#speed-unit-and-kmh-values-verified-r8w-and-r8).

### R8 differences (Verified, R8, UI firmware 145)

The R8 file has the same length and the same 135 settings in the same order. In 15 test files that cycled the settings through their known values, everything in the map above gave the same result on the R8 except these:

| Setting | Byte | Mask | Values on the R8 |
|---|---|---|---|
| Auto Mute Alert Level | `0x15`, `0x52` | `0x08`, `0x1E` | Off `00 00`, Level 1 `08 02`, Level 2 `08 04`, Level 3 `08 06`, Level 4 `08 08`, Level 5 `08 0A` |
| Alert Temporary Volume | `0x52` | `0x01` | On `00`, Off `01` |
| K Band Bogey Level | `0x2C` | `0x0F` | Level 1 to 5 only, `01` to `05`. The detector lowers a higher value |
| Alert Display | `0x2A` | `0x0C` | Type 1 `04`, Type 2 `00`. The detector changes Type 3 to Type 2 |
| X Band, MRCD/T, and Gatso RT3/4 Color | `0x27`, `0x26`, `0x28` | `0x07` | Signal 0, Red 1, Blue 2, Green 3, Orange 4, Yellow 5, White 6, Violet 7 |
| K Band and Ka Band Color | `0x27`, `0x26` | `0x70` | the same numbers, times 16 |
| Gatso RT3/4 On/Off, Scan Icon | `0x29`, `0x25` | `0x01`, `0x10` | same as the R8w: On `00`, Off is the set bit. The official software (v2.27) shows both the wrong way round on the R8. With the bits set, the software says On and the detector's own menu says Off |

- The factory default for Auto Mute Alert Level is 8, read from the detector's own menu. The software only offers Off and 1 to 5 on the R8, so after a factory reset it shows a blank and refuses to save a file until a level is picked. Levels 6 to 8 aren't mapped.

### Speed Unit and km/h values (Verified, R8w and R8)

Speed Unit is byte `0x12`, mask `0x80`: mph `80`, km/h `00`. The speed settings keep their bytes and masks. In km/h the speeds are stored divided by 10. Every value below was stored to an R8w (UI firmware 144) and an R8 (UI firmware 145) and read back byte for byte. Both use the same values.

| Setting | Byte | Mask | km/h values |
|---|---|---|---|
| Auto City Speed | `0x2A` | `0xF0` | 10 to 100 km/h, `10` to `A0` |
| Red Light Camera Quiet Ride | `0x13` | `0x1F` | Off `00`, 80 to 140 km/h, `08` to `0E` |
| Quiet Ride | `0x12` | `0x0F` | Off `00`, 10 to 140 km/h, `01` to `0E` |
| Limit Speed | `0x11` | `0x1F` | Off `00`, 80 to 160 km/h, `08` to `10` |
| Speed Camera Alert Range | `0x24` | `0xE0` | Auto `00`, 300 m `20`, 600 m `40`, 760 m `60`, 900 m `80` |

## Settings map: R4w and R4

The R4w and R4 share a layout of their own, so the map above doesn't work on them. The software shows 116 settings, 19 fewer than on the R8w and R8. There are no rear attenuation, arrow color, block direction, or Rear K Band Mute settings.

All 116 are mapped, counting the [block fields](#k-and-ka-blocks). Verified on an R4w with UI firmware 129: 14 files that cycled the settings through their values were stored to the detector, and each one read back byte for byte. The same 14 files, built from the R4's own defaults, gave the same result on an R4 with UI firmware 143. The two have the same factory defaults. No two settings share a bit. A value is the byte with its mask applied, not shifted.

### R4w and R4: User Preference

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| Menu Mode | `0x1E` | `0x80` | Expert | Basic `00`, Expert `80` |
| Detection Mode | `0x12` | `0x60` | Highway | City `00`, Highway `20`, Advanced `40`, Auto City `60` |
| Bluetooth | `0x1C` | `0x40` | On | Off `00`, On `40` |
| Auto Mute Memory On/Off | `0x1D` | `0x80` | On | Off `00`, On `80` |
| Backlight Enable | `0x0D` | `0x04` | On | Off `00`, On `04` |
| GMT | `0x10` | `0x1F` | -8 | -12 `00`, -11 `01`, -10 `02`, -9 `03`, -8 `04`, -7 `05`, -6 `06`, -5 `07`, -4 `08`, -3 `09`, -2 `0A`, -1 `0B`, 0 `0C`, 1 `0D`, 2 `0E`, 3 `0F`, 4 `10`, 5 `11`, 6 `12`, 7 `13`, 8 `14`, 9 `15`, 10 `16`, 11 `17`, 12 `18` |
| DST | `0x11` | `0x80` | Off | Off `80`, On `00` |
| Low Battery Warning | `0x0D` | `0x02` | Off | Off `02`, On `00` |
| Vehicle Battery Saver | `0x13` | `0x40` | Off | Off `40`, On `00` |
| Self Test | `0x0D` | `0x01` | On | Off `00`, On `01` |
| Memory Quota | `0x5C` | `0x1F` | 1750/250 | 1750/250 `01`, 1700/300 `02`, 1650/350 `03`, 1600/400 `04`, 1550/450 `05`, 1500/500 `06`, 1450/550 `07`, 1400/600 `08`, 1350/650 `09`, 1300/700 `0A`, 1250/750 `0B`, 1200/800 `0C`, 1150/850 `0D`, 1100/900 `0E`, 1050/950 `0F`, 1000/1000 `10`, 950/1050 `11`, 900/1100 `12`, 850/1150 `13`, 800/1200 `14`, 750/1250 `15` |

### R4w and R4: Band Setting

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| X Sensitive | `0x16` | `0x38` | 100% | 30% `00`, 40% `08`, 50% `10`, 60% `18`, 70% `20`, 80% `28`, 90% `30`, 100% `38` |
| K Sensitive | `0x16` | `0x07` | 100% | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07` |
| Ka Sensitive | `0x15` | `0x07` | 100% | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07` |
| Auto City Speed | `0x1D` | `0x0F` | 40mph | 10mph `02`, 15mph `03`, 20mph `04`, 25mph `05`, 30mph `06`, 35mph `07`, 40mph `08`, 45mph `09`, 50mph `0A`, 55mph `0B`, 60mph `0C` |
| X Band On/Off | `0x0E` | `0x20` | Off | Off `20`, On `00` |
| K Band On/Off | `0x0E` | `0x10` | On | Off `00`, On `10` |
| Ka Band On/Off | `0x0E` | `0x08` | On | Off `00`, On `08` |
| Laser On/Off | `0x0E` | `0x04` | On | Off `00`, On `04` |
| Laser Gun ID On/Off | `0x23` | `0x01` | Off | Off `00`, On `01` |
| Laser Gun ID Voice On/Off | `0x24` | `0x40` | Off | Off `00`, On `40` |
| K POP On/Off | `0x13` | `0x20` | Off | Off `20`, On `00` |
| MRCD/T On/Off | `0x1B` | `0x40` | Off | Off `00`, On `40` |
| Gatso RT3/4 On/Off | `0x1C` | `0x01` | Off | Off `00`, On `01` |
| Ka POP On/Off | `0x0E` | `0x02` | Off | Off `02`, On `00` |
| K Filter | `0x0E` | `0x01` | On | Off `00`, On `01` |
| Ka Filter | `0x0E` | `0x80` | Off | Off `80`, On `00` |
| TSF | `0x0F` | `0x01` | Off | Off `01`, On `00` |
| K Narrow/Wide/Extended | `0x16` | `0xC0` | Wide | Narrow `00`, Wide `40`, Extended `80` |
| Ka Narrow/Wide/Segmentation | `0x0F` | `0x60` | Narrow | Narrow `20`, Wide `00`, Segmentation `40` |
| Ka Seg1 33.399 GHz to 33.705 GHz | `0x14` | `0x01` | On | Off `01`, On `00` |
| Ka Seg2 33.705 GHz to 33.903 GHz | `0x14` | `0x02` | On | Off `02`, On `00` |
| Ka Seg3 33.903 GHz to 34.191 GHz | `0x14` | `0x04` | On | Off `04`, On `00` |
| Ka Seg4 34.191 GHz to 34.587 GHz | `0x14` | `0x08` | On | Off `08`, On `00` |
| Ka Seg5 34.587 GHz to 34.803 GHz | `0x14` | `0x10` | On | Off `10`, On `00` |
| Ka Seg6 34.803 GHz to 35.163 GHz | `0x14` | `0x20` | On | Off `20`, On `00` |
| Ka Seg7 35.163 GHz to 35.379 GHz | `0x14` | `0x40` | On | Off `40`, On `00` |
| Ka Seg8 35.379 GHz to 35.613 GHz | `0x14` | `0x80` | On | Off `80`, On `00` |
| Ka Seg9 35.613 GHz to 35.701 GHz | `0x15` | `0x08` | On | Off `08`, On `00` |
| Priority | `0x17` | `0x60` | MRCD Ka | Signal `00`, MRCD Ka `20`, Ka MRCD `40` |
| Mute Memory Band Option | `0x17` | `0x08` | X K | X K `00`, X K Ka `08` |
| Auto Mute Memory Band Option | `0x1C` | `0x80` | X K | X K `00`, X K Ka `80` |
| Quiet Ride MRCD/T On/Off | `0x1E` | `0x20` | Off | Off `20`, On `00` |

### R4w and R4: GPS

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| GPS On/Off | `0x0D` | `0x80` | On | Off `00`, On `80` |
| Speed Camera Off/On | `0x11` | `0x40` | On | Off `00`, On `40` |
| Speed Camera Alert Range | `0x1D` | `0x70` | 1000ft | Auto `00`, 1000ft `10`, 2000ft `20`, 2500ft `30`, 3000ft `40` |
| Red Light Camera On/Off | `0x11` | `0x20` | On | Off `00`, On `20` |
| Red Light Camera Quiet Ride | `0x13` | `0x1F` | Off | Off `00`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11` |
| POI PassChime | `0x26` | `0x80` | Off | Off `00`, On `80` |
| Quiet Ride | `0x12` | `0x1F` | Off | Off `00`, 5mph `01`, 10mph `02`, 15mph `03`, 20mph `04`, 25mph `05`, 30mph `06`, 35mph `07`, 40mph `08`, 45mph `09`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11`, 90mph `12` |
| Limit Speed | `0x11` | `0x1F` | Off | Off `00`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11`, 90mph `12`, 95mph `13`, 100mph `14` |

### R4w and R4: Sound

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| Voice On/Off | `0x0E` | `0x40` | On | Off `00`, On `40` |
| Ka Frequency Voice | `0x17` | `0x10` | Off | Off `00`, On `10` |
| X Band Alert Tone | `0x1A` | `0xF0` | Tone 1 | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`, Tone 12 `C0` |
| K Band Alert Tone | `0x1A` | `0x0F` | Tone 2 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| K Band Bogey Tone | `0x24` | `0x07` | Tone 1 | Off `06`, Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05` |
| K Band Bogey Level | `0x24` | `0x38` | Level 3 | Level 1 `08`, Level 2 `10`, Level 3 `18`, Level 4 `20`, Level 5 `28` |
| MRCD Alert Tone | `0x1F` | `0x0F` | Tone 6 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Gatso RT3/4 Alert Tone | `0x1C` | `0x1E` | Tone 9 | Tone 1 `02`, Tone 2 `04`, Tone 3 `06`, Tone 4 `08`, Tone 5 `0A`, Tone 6 `0C`, Tone 7 `0E`, Tone 8 `10`, Tone 9 `12`, Tone 10 `14`, Tone 11 `16`, Tone 12 `18` |
| Ka Band Alert Tone | `0x19` | `0x0F` | Tone 3 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Ka Band Bogey Tone | `0x1F` | `0x70` | Tone 1 | Off `60`, Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50` |
| Laser Alert Tone | `0x19` | `0xF0` | Tone 4 | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`, Tone 12 `C0` |
| Auto Mute Alert Level | `0x21` | `0x07` | Level 5 | Off `00`, Level 1 `01`, Level 2 `02`, Level 3 `03`, Level 4 `04`, Level 5 `05` |
| Auto Mute Volume | `0x17` | `0x07` | Volume 2 | Volume 0 `00`, Volume 1 `01`, Volume 2 `02`, Volume 3 `03`, Volume 4 `04`, Volume 5 `05`, Volume 6 `06`, Volume 7 `07` |
| Alert Temporary Volume | `0x21` | `0x08` | Off | Off `08`, On `00` |
| Quiet Ride Volume | `0x25` | `0x78` | Volume 1 | Volume 0 `00`, Volume 1 `08`, Volume 2 `10`, Volume 3 `18`, Volume 4 `20`, Volume 5 `28`, Volume 6 `30`, Volume 7 `38`, Volume 8 `40` |
| Main Volume | `0x0C` | `0x0F` | Volume 4 | Volume 0 `00`, Volume 1 `01`, Volume 2 `02`, Volume 3 `03`, Volume 4 `04`, Volume 5 `05`, Volume 6 `06`, Volume 7 `07`, Volume 8 `08` |

### R4w and R4: Display

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| All Threat Display | `0x0F` | `0x10` | Off | Off `10`, On `00` |
| Background Color | `0x0F` | `0x0E` | Red | Blue `00`, Amber `02`, Green `04`, Pink `06`, Gray `08`, Red `0A`, White `0C`, Violet `0E` |
| X Band Color | `0x27` | `0x07` | Signal | Violet `07`, White `06`, Yellow `05`, Orange `04`, Green `03`, Blue `02`, Red `01`, Signal `00` |
| K Band Color | `0x27` | `0x38` | Signal | Violet `38`, White `30`, Yellow `28`, Orange `20`, Green `18`, Blue `10`, Red `08`, Signal `00` |
| MRCD/T Color | `0x26` | `0x38` | Signal | Violet `38`, White `30`, Yellow `28`, Orange `20`, Green `18`, Blue `10`, Red `08`, Signal `00` |
| Gatso RT3/4 Color | `0x26` | `0x07` | Signal | Violet `07`, White `06`, Yellow `05`, Orange `04`, Green `03`, Blue `02`, Red `01`, Signal `00` |
| Ka Band Color | `0x25` | `0x07` | Signal | Violet `07`, White `06`, Yellow `05`, Orange `04`, Green `03`, Blue `02`, Red `01`, Signal `00` |
| Main Display | `0x1E` | `0x18` | Mode | Mode `08`, Scan `00`, Time `10` |
| Scan Icon | `0x27` | `0x40` | Off | Off `00`, On `40` |
| Left Display | `0x10` | `0xE0` | Speed | Elevation `20`, Voltage `40`, Compass `60`, Speed `80`, Speed + Compass `A0` |
| Alert Display | `0x26` | `0x40` | Type 1 | Type 1 `40`, Type 2 `00` |
| Dark mode Brightness | `0x1E` | `0x07` | Dimmer | Bright `04`, Dim `03`, Dimmer `02` |
| Auto Dim Mode | `0x1C` | `0x20` | Sensor | Time `00`, Sensor `20` |
| Auto Dim Set Bright Time | `0x18` | `0x0F` | 6:30am | 5:30am `00`, 5:45am `01`, 6:00am `02`, 6:15am `03`, 6:30am `04`, 6:45am `05`, 7:00am `06`, 7:15am `07`, 7:30am `08` |
| Auto Dim Set Bright Brightness | `0x1B` | `0x38` | Bright | Bright `20`, Dim `18`, Dimmer `10` |
| Auto Dim Set Dim Time | `0x18` | `0xF0` | 6:00pm | 5:00pm `00`, 5:15pm `10`, 5:30pm `20`, 5:45pm `30`, 6:00pm `40`, 6:15pm `50`, 6:30pm `60`, 6:45pm `70`, 7:00pm `80`, 7:15pm `90`, 7:30pm `A0`, 7:45pm `B0`, 8:00pm `C0` |
| Auto Dim Set Dim Brightness | `0x1B` | `0x07` | Dim | Bright `04`, Dim `03`, Dimmer `02`, Dark `01`, Off `00` |
| Main Dim | `0x0C` | `0x70` | Auto | Auto `50`, Bright `40`, Dim `30`, Dimmer `20`, Dark `10`, Off `00` |

### R4w and R4: Speed Unit and km/h values (Verified, R4w and R4)

Speed Unit is byte `0x12`, mask `0x80`: mph `80`, km/h `00`. The speed settings use the same bytes and masks in both units. In km/h the speeds are stored divided by 10. Every value below was stored to an R4w (UI firmware 129) and an R4 (UI firmware 143) and read back byte for byte. Both use the same values.

| Setting | Byte | Mask | km/h values |
|---|---|---|---|
| Auto City Speed | `0x1D` | `0x0F` | 10 to 100 km/h, `01` to `0A` |
| Speed Camera Alert Range | `0x1D` | `0x70` | Auto `00`, 300 m `10`, 600 m `20`, 760 m `30`, 900 m `40` |
| Red Light Camera Quiet Ride | `0x13` | `0x1F` | Off `00`, 80 to 140 km/h, `08` to `0E` |
| Quiet Ride | `0x12` | `0x1F` | Off `00`, 10 to 140 km/h, `01` to `0E` |
| Limit Speed | `0x11` | `0x1F` | Off `00`, 80 to 160 km/h, `08` to `10` |

### Laser jammer settings (Verified, R4w, UI firmware 129)

The software (v2.27, macOS) shows no laser jammer settings, but the saved file holds them. Read on an R4w with Uniden laser jammers, changing the settings in the detector's own menu between saves. On an R4 with jammers (UI firmware 143) the same bits matched its menu at one set of values, Verified for those values only.

| Setting | Byte | Mask | Values |
|---|---|---|---|
| Laser TP | `0x23`, `0x2A` | `0x02`, `0x40` | On `00 00`, Off `02 40` |
| Laser TP Mode | `0x23` | `0x0C` | Constant `00`, Pulse `04`, Receive `08` |
| Laser TP1, TP2 | `0x23` | `0x30`, `0xC0` | direction, see below |
| Laser TP3, TP4, TP5, TP6 | `0x22` | `0x03`, `0x0C`, `0x30`, `0xC0` | direction, see below |
| Laser TP1 to TP6 in use | `0x2A` | `0x01`, `0x02`, `0x04`, `0x08`, `0x10`, `0x20` | set when the head is in use, clear when it is Off |
| Pulse On | `0x20` | `0x07` | seconds minus 3. 4 s `01` and 10 s `07` seen |
| Pulse Off | `0x20` | `0x30` | 30 s `00`, 60 s `30` |
| Any Button Rx | `0x20` | `0x80` | Off `00`, On `80` |
| Power Button Rx | `0x21` | `0x70` | Toggle `00`, 30 s `50` |

- Direction is a 2-bit number at the mask's position: 0 Front Rx, 1 Front Tx, 2 Rear Rx, 3 Rear Tx. It reads 0 when the head is Off.
- **You can't set these from a file with the official software.** When it opens a file it replaces the jammer bits with the detector's own, so a store leaves them alone, Laser TP included. It still reports success. Set them in the detector's menu.
- The other values of the pulse and power button settings aren't mapped.
- The R8w and R8 keep the detector's own jammer values the same way when a file is opened. Verified on an R8 with jammers, and seen on the R8w in bytes `0x2D` and `0x50`. Their jammer bits aren't fully mapped yet.

### K levels in City mode (Verified, R4w and R4)

With Detection Mode on City, the software (v2.27) shows a different level for the same K block and User K block bytes. The bytes don't change. Highway, Advanced, and Auto City show the level as mapped, and so do the Ka blocks.

| Stored level | 46 to 84 (0.5 to 2.5) | 95 (3.0) | 106 (3.5) | 117 (4.0) | 128 (4.5) | 255 (5.0) |
|---|---|---|---|---|---|---|
| Shown in City | 0.5 | 1.0 | 2.0 | 2.5 | 5.0 | 5.0 |

The R8 also showed lower levels in the City test files. Whether the detector itself filters differently in City, or only the software's display changes, is open.

## Settings map: R3

The R3's file is the smallest, 49 bytes, with a layout of its own. The software shows 69 settings. K Block1 to 3 are plain on, weak, mute, and off settings with fixed frequencies, and there are no user K blocks, Ka blocks, or laser jammer settings.

All 69 are mapped. Verified on an R3 with UI firmware 166: 14 files that cycled the settings through their values were stored to the detector and read back byte for byte, except for the K width problem below. No two settings share a bit. A value is the byte with its mask applied, not shifted.

### R3: User Preference

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| Detection Mode | `0x0C`, `0x0F` | `0x08`, `0x40` | Highway | City `00 40`, Highway `08 40`, Advanced `00 00` |
| Auto Mute On/Off | `0x0D` | `0x08` | On | Off `00`, On `08` |
| Backlight Enable | `0x0D` | `0x04` | On | Off `00`, On `04` |
| GMT | `0x14` | `0x1F` | -8 | -12 `00`, -11 `01`, -10 `02`, -9 `03`, -8 `04`, -7 `05`, -6 `06`, -5 `07`, -4 `08`, -3 `09`, -2 `0A`, -1 `0B`, 0 `0C`, 1 `0D`, 2 `0E`, 3 `0F`, 4 `10`, 5 `11`, 6 `12`, 7 `13`, 8 `14`, 9 `15`, 10 `16`, 11 `17`, 12 `18` |
| DST | `0x16` | `0x20` | Off | Off `20`, On `00` |
| Low Battery Warning | `0x0D` | `0x02` | Off | Off `02`, On `00` |
| Vehicle Battery Saver | `0x16` | `0x10` | Off | Off `10`, On `00` |
| Self Test | `0x0D` | `0x01` | On | Off `00`, On `01` |

### R3: Band Setting

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| X Sensitive | `0x1E` | `0x38` | 100% | 30% `00`, 40% `08`, 50% `10`, 60% `18`, 70% `20`, 80% `28`, 90% `30`, 100% `38` |
| K Sensitive | `0x1E` | `0x07` | 100% | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07` |
| Ka Sensitive | `0x1D` | `0x07` | 100% | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07` |
| X Band On/Off | `0x0E` | `0x20` | Off | Off `20`, On `00` |
| K Band On/Off | `0x0E` | `0x10` | On | Off `00`, On `10` |
| Ka Band On/Off | `0x0E` | `0x08` | On | Off `00`, On `08` |
| Laser On/Off | `0x0E` | `0x04` | On | Off `00`, On `04` |
| K POP On/Off | `0x17` | `0x20` | Off | Off `20`, On `00` |
| MRCD On/Off | `0x1E` | `0x80` | Off | Off `00`, On `80` |
| Gatso RT3/4 On/Off | `0x18` | `0x10` | Off | Off `00`, On `10` |
| Ka POP On/Off | `0x0E` | `0x02` | Off | Off `02`, On `00` |
| K Filter | `0x0E` | `0x01` | On | Off `00`, On `01` |
| Ka Filter | `0x0E` | `0x80` | Off | Off `80`, On `00` |
| TSF | `0x0F` | `0x01` | Off | Off `01`, On `00` |
| K Narrow/Wide/Extended | `0x0C`, `0x1A` | `0x80`, `0x80` | Wide | Narrow `00 80`, Wide `80 80`, Extended `00 00` |
| Ka Narrow/Wide/Segmentation | `0x0F`, `0x1F` | `0x02`, `0x10` | Narrow | Narrow `02 00`, Wide `00 00`, Segmentation `00 10` |
| Ka Seg1 33.399 GHz to 33.705 GHz | `0x1C` | `0x01` | On | Off `01`, On `00` |
| Ka Seg2 33.705 GHz to 33.903 GHz | `0x1C` | `0x02` | On | Off `02`, On `00` |
| Ka Seg3 33.903 GHz to 34.191 GHz | `0x1C` | `0x04` | On | Off `04`, On `00` |
| Ka Seg4 34.191 GHz to 34.587 GHz | `0x1C` | `0x08` | On | Off `08`, On `00` |
| Ka Seg5 34.587 GHz to 34.803 GHz | `0x1C` | `0x10` | On | Off `10`, On `00` |
| Ka Seg6 34.803 GHz to 35.163 GHz | `0x1C` | `0x20` | On | Off `20`, On `00` |
| Ka Seg7 35.163 GHz to 35.379 GHz | `0x1C` | `0x40` | On | Off `40`, On `00` |
| Ka Seg8 35.379 GHz to 35.613 GHz | `0x1C` | `0x80` | On | Off `80`, On `00` |
| Ka Seg9 35.613 GHz to 35.829 GHz | `0x1D` | `0x08` | On | Off `08`, On `00` |
| Ka Seg10 35.829 GHz to 36.001 GHz | `0x1D` | `0x10` | On | Off `10`, On `00` |
| Priority | `0x1D`, `0x1F` | `0x80`, `0x08` | MRCD Ka | Signal `00 08`, MRCD Ka `00 00`, Ka MRCD `80 00` |
| Mute Memory Band Option | `0x1F` | `0x40` | X K | X K `00`, X K Ka `40` |
| Quiet Ride MRCD On/Off | `0x1A` | `0x08` | Off | Off `08`, On `00` |

### R3: GPS

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| GPS On/Off | `0x0D` | `0x80` | On | Off `00`, On `80` |
| Speed Camera Off/On | `0x15` | `0x40` | On | Off `00`, On `40` |
| Speed Camera Alert Range | `0x1A` | `0x70` | 1000ft | Auto `00`, 1000ft `10`, 2000ft `20`, 2500ft `30`, 3000ft `40` |
| Red Light Camera On/Off | `0x15` | `0x20` | On | Off `00`, On `20` |
| Red Light Camera Quiet Ride | `0x17` | `0x1F` | Off | Off `00`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11` |
| Quiet Ride | `0x16`, `0x17` | `0x0F`, `0x40` | Off | Off `00 40`, 5mph `01 40`, 10mph `02 40`, 15mph `03 40`, 20mph `04 40`, 25mph `05 40`, 30mph `06 40`, 35mph `07 40`, 40mph `08 40`, 45mph `09 40`, 50mph `0A 40`, 55mph `00 00`, 60mph `01 00`, 65mph `02 00`, 70mph `03 00`, 75mph `04 00`, 80mph `05 00`, 85mph `06 00`, 90mph `07 00` |
| Limit Speed | `0x15` | `0x1F` | Off | Off `00`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11`, 90mph `12`, 95mph `13`, 100mph `14` |

### R3: Sound

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| Voice On/Off | `0x0E` | `0x40` | On | Off `00`, On `40` |
| Ka Frequency Voice | `0x1F` | `0x20` | Off | Off `00`, On `20` |
| X Band Alert Tone | `0x22` | `0xF0` | Tone 1 | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`, Tone 12 `C0` |
| K Band Alert Tone | `0x22` | `0x0F` | Tone 2 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| MRCD Alert Tone | `0x1B` | `0x0F` | Tone 6 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Gatso RT3/4 Alert Tone | `0x18` | `0x0F` | Tone 9 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Ka Band Alert Tone | `0x21` | `0x0F` | Tone 3 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Ka Band Bogey Tone | `0x1B` | `0x70` | Tone 1 | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50` |
| Laser Alert Tone | `0x21` | `0xF0` | Tone 4 | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`, Tone 12 `C0` |
| Auto Mute Volume | `0x1F` | `0x07` | Volume 2 | Volume 0 `00`, Volume 1 `01`, Volume 2 `02`, Volume 3 `03`, Volume 4 `04`, Volume 5 `05` |
| Main Volume | `0x0C` | `0x07` | Volume 4 | Volume 0 `00`, Volume 1 `01`, Volume 2 `02`, Volume 3 `03`, Volume 4 `04`, Volume 5 `05`, Volume 6 `06` |

### R3: Display

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| All Threat Display | `0x0F` | `0x20` | Off | Off `20`, On `00` |
| Background Color | `0x0F` | `0x1C` | Red | Blue `00`, Amber `04`, Green `08`, Pink `0C`, Gray `10`, Red `14`, White `18`, Purple `1C` |
| Main Display | `0x16`, `0x1E` | `0x40`, `0x40` | Mode | Mode `40 40`, Scan `40 00`, Time `00 00` |
| Left Display | `0x14` | `0xE0` | Speed | Elevation `20`, Voltage `40`, Compass `60`, Speed `80`, Speed + Compass `A0` |
| Dark mode Brightness | `0x1A` | `0x07` | Dimmer | Bright `04`, Dim `03`, Dimmer `02` |
| Auto Dim Set Bright Time | `0x20` | `0x0F` | 6:30am | 5:30am `00`, 5:45am `01`, 6:00am `02`, 6:15am `03`, 6:30am `04`, 6:45am `05`, 7:00am `06`, 7:15am `07`, 7:30am `08` |
| Auto Dim Set Bright Brightness | `0x23` | `0x38` | Bright | Bright `20`, Dim `18`, Dimmer `10` |
| Auto Dim Set Dim Time | `0x20` | `0xF0` | 6:00pm | 5:00pm `00`, 5:15pm `10`, 5:30pm `20`, 5:45pm `30`, 6:00pm `40`, 6:15pm `50`, 6:30pm `60`, 6:45pm `70`, 7:00pm `80`, 7:15pm `90`, 7:30pm `A0`, 7:45pm `B0`, 8:00pm `C0` |
| Auto Dim Set Dim Brightness | `0x23` | `0x07` | Dim | Bright `04`, Dim `03`, Dimmer `02`, Dark `01`, Off `00` |
| Main Dim | `0x0C` | `0x70` | Auto | Auto `50`, Bright `40`, Dim `30`, Dimmer `20`, Dark `10`, Off `00` |

### R3: Speed Unit and km/h values (Verified, R3, UI firmware 166)

Speed Unit is byte `0x16`, mask `0x80`: mph `80`, km/h `00`. The speed settings use the same bytes and masks in both units. Every value below was stored to the detector and read back. With a range other than 300 m the software also changed K width, as described below.

| Setting | Byte | Mask | km/h values |
|---|---|---|---|
| Speed Camera Alert Range | `0x1A` | `0x70` | Auto `00`, 300 m `10`, 600 m `20`, 760 m `30`, 900 m `40` |
| Red Light Camera Quiet Ride | `0x17` | `0x1F` | Off `00`, 80 to 140 km/h, the speed divided by 10, `08` to `0E` |
| Quiet Ride | `0x16`, `0x17` | `0x0F`, `0x40` | Off `00 40`, 10 to 80 km/h `01 40` to `08 40`, 90 to 140 km/h `00 00` to `05 00` |
| Limit Speed | `0x15` | `0x1F` | Off `00`, 80 to 160 km/h, the speed divided by 10, `08` to `10` |

### Opening a file can change K Narrow/Wide/Extended (Verified, R3, UI firmware 166)

The official software (v2.27, macOS) sets this value wrong when it opens an R3 file, depending on Speed Camera Alert Range. A store then sends the wrong value.

| Speed Camera Alert Range in the file | K width in the file | What the software opens |
|---|---|---|
| 1000ft | Narrow or Wide | the same |
| 1000ft | Extended | Narrow |
| Auto, 2000ft, 2500ft, or 3000ft | any | Extended |

- It happens when the file is opened, before anything is stored. The other settings come through correctly.
- Bit 7 of byte `0x1A` is part of K width. The software fills it from Speed Camera Alert Range, which sits next to it in the same byte.
- The same happens in km/h: 300 m acts like 1000ft, and Auto, 600 m, 760 m, and 900 m open K as Extended.
- Use 1000ft (300 m) with Narrow or Wide, or check K width in the software after you open a file and set it again if it is wrong.

## Settings map: R7

The R7's file is the same length as the R8's, and its K blocks and User K blocks sit in the same places. Many of its other settings don't, so don't use the R8 map. It has no Ka blocks, and the software shows no laser jammer settings.

All 120 settings are mapped, counting the block fields. Verified on an R7 with UI firmware 153: 14 files that cycled the settings through their values, and 15 more with every km/h value, were stored to the detector and read back byte for byte. Apart from the packed block records, no two settings share a bit. A value is the byte with its mask applied, not shifted. Names are the ones the software shows, including its spelling "Gatsp".

### R7: User Preference

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| Menu Mode | `0x20` | `0x80` | Expert | Basic `00`, Expert `80` |
| Detection Mode | `0x14`, `0x17` | `0x08`, `0x40` | Highway | City `00 40`, Highway `08 40`, Advanced `00 00` |
| Auto Mute Memory On/Off | `0x22` | `0x40` | On | Off `00`, On `40` |
| GMT | `0x10` | `0x1F` | -8 | -12 `00`, -11 `01`, -10 `02`, -9 `03`, -8 `04`, -7 `05`, -6 `06`, -5 `07`, -4 `08`, -3 `09`, -2 `0A`, -1 `0B`, 0 `0C`, 1 `0D`, 2 `0E`, 3 `0F`, 4 `10`, 5 `11`, 6 `12`, 7 `13`, 8 `14`, 9 `15`, 10 `16`, 11 `17`, 12 `18` |
| DST | `0x12` | `0x20` | Off | Off `20`, On `00` |
| Low Battery Warning | `0x15` | `0x02` | Off | Off `02`, On `00` |
| Vehicle Battery Saver | `0x12` | `0x10` | Off | Off `10`, On `00` |
| Self Test | `0x15` | `0x01` | On | Off `00`, On `01` |
| Memory Quota | `0x10C` | `0x1F` | 1750/250 | 1750/250 `01`, 1700/300 `02`, 1650/350 `03`, 1600/400 `04`, 1550/450 `05`, 1500/500 `06`, 1450/550 `07`, 1400/600 `08`, 1350/650 `09`, 1300/700 `0A`, 1250/750 `0B`, 1200/800 `0C`, 1150/850 `0D`, 1100/900 `0E`, 1050/950 `0F`, 1000/1000 `10`, 950/1050 `11`, 900/1100 `12`, 850/1150 `13`, 800/1200 `14`, 750/1250 `15` |

### R7: Band Setting

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| X Sensitive | `0x1A` | `0x38` | 100% | 30% `00`, 40% `08`, 50% `10`, 60% `18`, 70% `20`, 80% `28`, 90% `30`, 100% `38` |
| K Sensitive | `0x1A` | `0x07` | 100% | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07` |
| Ka Sensitive | `0x19` | `0x07` | 100% | 30% `00`, 40% `01`, 50% `02`, 60% `03`, 70% `04`, 80% `05`, 90% `06`, 100% `07` |
| Rear K Attenuation | `0x25` | `0x0F` | 100% | 30% `01`, 40% `02`, 50% `03`, 60% `04`, 70% `05`, 80% `06`, 90% `07`, 100% `08` |
| Rear Ka Attenuation | `0x2C` | `0xF0` | 100% | 30% `10`, 40% `20`, 50% `30`, 60% `40`, 70% `50`, 80% `60`, 90% `70`, 100% `80` |
| Rear X Attenuation | `0x2C` | `0x0F` | 100% | 30% `01`, 40% `02`, 50% `03`, 60% `04`, 70% `05`, 80% `06`, 90% `07`, 100% `08` |
| X Band On/Off | `0x16` | `0x20` | Off | Off `20`, On `00` |
| K Band On/Off | `0x16` | `0x10` | On | Off `00`, On `10` |
| Ka Band On/Off | `0x16` | `0x08` | On | Off `00`, On `08` |
| Laser On/Off | `0x16` | `0x04` | On | Off `00`, On `04` |
| Laser Gun ID On/Off | `0x22` | `0x80` | Off | Off `80`, On `00` |
| K POP On/Off | `0x13` | `0x20` | Off | Off `20`, On `00` |
| MRCD On/Off | `0x1A` | `0x80` | Off | Off `00`, On `80` |
| Gatso RT3/4 On/Off | `0x2F` | `0x80` | Off | Off `80`, On `00` |
| Ka POP On/Off | `0x16` | `0x02` | Off | Off `02`, On `00` |
| K Filter | `0x16` | `0x01` | On | Off `00`, On `01` |
| Ka Filter | `0x16` | `0x80` | Off | Off `80`, On `00` |
| TSF | `0x17` | `0x01` | Off | Off `01`, On `00` |
| K Narrow/Wide/Extended | `0x14`, `0x22` | `0x80`, `0x20` | Wide | Narrow `00 20`, Wide `80 20`, Extended `80 00` |
| Ka Narrow/Wide/Segmentation | `0x17`, `0x1B` | `0x02`, `0x10` | Narrow | Narrow `02 00`, Wide `00 00`, Segmentation `00 10` |
| Ka Seg1 33.399 GHz to 33.705 GHz | `0x18` | `0x01` | On | Off `01`, On `00` |
| Ka Seg2 33.705 GHz to 33.903 GHz | `0x18` | `0x02` | On | Off `02`, On `00` |
| Ka Seg3 33.903 GHz to 34.191 GHz | `0x18` | `0x04` | On | Off `04`, On `00` |
| Ka Seg4 34.191 GHz to 34.587 GHz | `0x18` | `0x08` | On | Off `08`, On `00` |
| Ka Seg5 34.587 GHz to 34.803 GHz | `0x18` | `0x10` | On | Off `10`, On `00` |
| Ka Seg6 34.803 GHz to 35.163 GHz | `0x18` | `0x20` | On | Off `20`, On `00` |
| Ka Seg7 35.163 GHz to 35.379 GHz | `0x18` | `0x40` | On | Off `40`, On `00` |
| Ka Seg8 35.379 GHz to 35.613 GHz | `0x18` | `0x80` | On | Off `80`, On `00` |
| Ka Seg9 35.613 GHz to 35.701 GHz | `0x19` | `0x08` | On | Off `08`, On `00` |
| Priority | `0x19`, `0x1B` | `0x80`, `0x08` | MRCD Ka | Signal `00 08`, MRCD Ka `00 00`, Ka MRCD `80 00` |
| Mute Memory Band Option | `0x1B` | `0x40` | X K | X K `00`, X K Ka `40` |
| Auto Mute Memory Band Option | `0x29` | `0x01` | X K | X K `00`, X K Ka `01` |
| Rear K Band Mute | `0x24` | `0x01` | Off | Off `01`, On `00` |
| Quiet Ride MRCD On/Off | `0x20` | `0x40` | Off | Off `40`, On `00` |

### R7: GPS

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| GPS On/Off | `0x15` | `0x80` | On | Off `00`, On `80` |
| Speed Camera Off/On | `0x11` | `0x40` | On | Off `00`, On `40` |
| Speed Camera Alert Range | `0x24` | `0xE0` | 1000ft | Auto `00`, 1000ft `20`, 2000ft `40`, 2500ft `60`, 3000ft `80` |
| Red Light Camera On/Off | `0x11` | `0x20` | On | Off `00`, On `20` |
| Red Light Camera Quiet Ride | `0x13` | `0x1F` | Off | Off `00`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11` |
| POI PassChime | `0x2B` | `0x08` | Off | Off `08`, On `00` |
| Quiet Ride | `0x12`, `0x13` | `0x0F`, `0x40` | Off | Off `00 40`, 5mph `01 40`, 10mph `02 40`, 15mph `03 40`, 20mph `04 40`, 25mph `05 40`, 30mph `06 40`, 35mph `07 40`, 40mph `08 40`, 45mph `09 40`, 50mph `0A 40`, 55mph `00 00`, 60mph `01 00`, 65mph `02 00`, 70mph `03 00`, 75mph `04 00`, 80mph `05 00`, 85mph `06 00`, 90mph `07 00` |
| Limit Speed | `0x11` | `0x1F` | Off | Off `00`, 50mph `0A`, 55mph `0B`, 60mph `0C`, 65mph `0D`, 70mph `0E`, 75mph `0F`, 80mph `10`, 85mph `11`, 90mph `12`, 95mph `13`, 100mph `14` |

### R7: Sound

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| Voice On/Off | `0x16` | `0x40` | On | Off `00`, On `40` |
| Ka Frequency Voice | `0x1B` | `0x20` | Off | Off `00`, On `20` |
| X Band Alert Tone | `0x1E` | `0xF0` | Tone 1 | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`, Tone 12 `C0` |
| K Band Alert Tone | `0x1E` | `0x0F` | Tone 2 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| K Band Bogey Tone | `0x2B` | `0x70` | Tone 1 | Off `60`, Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50` |
| K Band Bogey Level | `0x2E` | `0xF0` | Level 4 | Level 1 `10`, Level 2 `20`, Level 3 `30`, Level 4 `40`, Level 5 `50`, Level 6 `60`, Level 7 `70`, Level 8 `80` |
| MRCD Alert Tone | `0x23` | `0x0F` | Tone 6 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Gatso RT3/4 Alert Tone | `0x2E` | `0x0F` | Tone 9 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Ka Band Alert Tone | `0x1D` | `0x0F` | Tone 3 | Tone 1 `01`, Tone 2 `02`, Tone 3 `03`, Tone 4 `04`, Tone 5 `05`, Tone 6 `06`, Tone 7 `07`, Tone 8 `08`, Tone 9 `09`, Tone 10 `0A`, Tone 11 `0B`, Tone 12 `0C` |
| Ka Band Bogey Tone | `0x23` | `0x70` | Tone 1 | Off `60`, Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50` |
| Laser Alert Tone | `0x1D` | `0xF0` | Tone 4 | Tone 1 `10`, Tone 2 `20`, Tone 3 `30`, Tone 4 `40`, Tone 5 `50`, Tone 6 `60`, Tone 7 `70`, Tone 8 `80`, Tone 9 `90`, Tone 10 `A0`, Tone 11 `B0`, Tone 12 `C0` |
| Auto Mute Alert Level | `0x15`, `0x2D` | `0x08`, `0x1E` | Level 8 | Off `00 00`, Level 1 `08 02`, Level 2 `08 04`, Level 3 `08 06`, Level 4 `08 08`, Level 5 `08 0A`, Level 6 `08 0C`, Level 7 `08 0E`, Level 8 `08 10` |
| Auto Mute Volume | `0x1B` | `0x07` | Volume 2 | Volume 0 `00`, Volume 1 `01`, Volume 2 `02`, Volume 3 `03`, Volume 4 `04`, Volume 5 `05`, Volume 6 `06`, Volume 7 `07` |
| Alert Temporary Volume | `0x2D` | `0x01` | Off | Off `01`, On `00` |
| Quiet Ride Volume | `0x24` | `0x1E` | Volume 1 | Volume 0 `00`, Volume 1 `02`, Volume 2 `04`, Volume 3 `06`, Volume 4 `08`, Volume 5 `0A`, Volume 6 `0C`, Volume 7 `0E`, Volume 8 `10` |
| Main Volume | `0x14`, `0x21` | `0x07`, `0x80` | Volume 4 | Volume 0 `00 80`, Volume 1 `01 80`, Volume 2 `02 80`, Volume 3 `03 80`, Volume 4 `04 80`, Volume 5 `05 80`, Volume 6 `06 80`, Volume 7 `07 80`, Volume 8 `06 00` |

### R7: Display

| Setting | Byte | Mask | Factory | Values |
|---|---|---|---|---|
| All Threat Display | `0x17` | `0x20` | Off | Off `20`, On `00` |
| Background Color | `0x17` | `0x1C` | Red | Blue `00`, Amber `04`, Green `08`, Pink `0C`, Gray `10`, Red `14`, White `18`, Violet `1C` |
| X Band Arrow Color | `0x21` | `0x07` | Red | Violet `00`, White `01`, Yellow `02`, Orange `03`, Green `04`, Blue `05`, Red `06` |
| K Band Arrow Color | `0x21` | `0x38` | Red | Violet `00`, White `08`, Yellow `10`, Orange `18`, Green `20`, Blue `28`, Red `30` |
| MRCD Arrow Color | `0x20` | `0x07` | Red | Violet `00`, White `01`, Yellow `02`, Orange `03`, Green `04`, Blue `05`, Red `06` |
| Gatsp RT3/4 Arrow Color | `0x2F` | `0x70` | Red | Violet `00`, White `10`, Yellow `20`, Orange `30`, Green `40`, Blue `50`, Red `60` |
| Ka Band Arrow Color | `0x20` | `0x38` | Red | Violet `00`, White `08`, Yellow `10`, Orange `18`, Green `20`, Blue `28`, Red `30` |
| X Band Color | `0x27` | `0x0F` | Signal | Violet `00`, White `01`, Yellow `02`, Orange `03`, Green `04`, Blue `05`, Red `06`, Arrow `07`, Signal `08` |
| K Band Color | `0x27` | `0xF0` | Signal | Violet `00`, White `10`, Yellow `20`, Orange `30`, Green `40`, Blue `50`, Red `60`, Arrow `70`, Signal `80` |
| MRCD Color | `0x26` | `0x0F` | Signal | Violet `00`, White `01`, Yellow `02`, Orange `03`, Green `04`, Blue `05`, Red `06`, Arrow `07`, Signal `08` |
| Gatso RT3/4 Color | `0x2F` | `0x0F` | Signal | Violet `00`, White `01`, Yellow `02`, Orange `03`, Green `04`, Blue `05`, Red `06`, Arrow `07`, Signal `08` |
| Ka Band Color | `0x26` | `0xF0` | Signal | Violet `00`, White `10`, Yellow `20`, Orange `30`, Green `40`, Blue `50`, Red `60`, Arrow `70`, Signal `80` |
| Main Display | `0x12`, `0x1A` | `0x40`, `0x40` | Mode | Mode `40 40`, Scan `40 00`, Time `00 00` |
| Scan Icon | `0x25` | `0x10` | Off | Off `10`, On `00` |
| Left Display | `0x10` | `0xE0` | Speed | Elevation `20`, Voltage `40`, Compass `60`, Speed `80`, Speed + Compass `A0` |
| Alert Display | `0x19` | `0x20` | Type 1 | Type 1 `20`, Type 2 `00` |
| Dark mode Brightness | `0x22` | `0x07` | Dimmer | Bright `04`, Dim `03`, Dimmer `02` |
| Auto Dim Set Bright Brightness | `0x1F` | `0x38` | Bright | Bright `20`, Dim `18`, Dimmer `10` |
| Auto Dim Set Dim Brightness | `0x1F` | `0x07` | Dim | Bright `04`, Dim `03`, Dimmer `02`, Dark `01`, Off `00` |
| Main Dim | `0x14` | `0x70` | Auto | Auto `50`, Bright `40`, Dim `30`, Dimmer `20`, Dark `10`, Off `00` |

### R7: Speed Unit and km/h values

Speed Unit is byte `0x12`, mask `0x80`: mph `80`, km/h `00`. The speed settings use the same bytes and masks in both units. In km/h they hold these values:

| Setting | Byte | Mask | km/h values |
|---|---|---|---|
| Speed Camera Alert Range | `0x24` | `0xE0` | Auto `00`, 300 m `20`, 600 m `40`, 760 m `60`, 900 m `80` |
| Red Light Camera Quiet Ride | `0x13` | `0x1F` | Off `00`, 80 to 140 km/h, the speed divided by 10, `08` to `0E` |
| Quiet Ride | `0x12`, `0x13` | `0x0F`, `0x40` | Off `00 40`, 10 to 80 km/h `01 40` to `08 40`, 90 to 140 km/h `00 00` to `05 00` |
| Limit Speed | `0x11` | `0x1F` | Off `00`, 80 to 160 km/h, the speed divided by 10, `08` to `10` |

- In City mode the software shows lower K levels for the same bytes, as on the [R4w](#k-levels-in-city-mode-verified-r4w-and-r4). Seen so far: 1.0 shows as 0.5, 3.5 as 0.5, and 5.5 as 4.5.
- Bytes `0x1C`, `0x51`, and `0x54` didn't change with any setting in the software. When it opens a file it keeps the detector's own values there. What they hold is open.
- A factory reset leaves saved User K block ranges in place.

## Quirks

- Changing Speed Unit to km/h in the software empties every speed setting (Verified on every mapped model). The R8w and R8 wouldn't save until they were filled in. Change the speed settings together with the unit. The stored number is a step, 5 mph or 10 km/h each, so changing only the unit bit turns 35 mph into 70 km/h.
- A load or a store sometimes fails with a message. After a failed store, open the file again before you retry. A retry without that reported success but left the detector's old settings in place. Verified on the R8w.
- On the R8w, bytes `0x1C`, `0x2D`, `0x50`, `0x52`, `0x56`, and `0x57` can change after a factory reset, but opening a file doesn't change them. The software keeps the detector's own values. On the R8, `0x52` holds Auto Mute Alert Level and Alert Temporary Volume. `0x2D` and `0x50` are laser jammer settings. What the rest hold is open.
- A factory reset doesn't change Memory Quota, so the Factory column shows what the test detector had. The factory value is 1000/1000, read from the detector's own menu.
- On the R8, R4w, and R4, the software labels two maximum frequency rows wrong. K Block2's row reads "K Block1 2ilter Maximum Frequency" and K Block3's reads "K Block1 Filter Maximum Frequency".
