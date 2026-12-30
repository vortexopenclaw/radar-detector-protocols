# Concepts

The ideas every detector page builds on, explained once. Each brand page then covers only what's different. Facts here carry the same **Verified** and **Inferred** labels as the brand pages, and the brand page wins if the two ever disagree.

## The pieces of a session

Every detector on this site follows the same broad steps. What changes is how much each step asks of you.

1. **Find it.** Scan for its advert, by name or by service UUID.
2. **Connect, and pair if it needs a bond.**
3. **Discover services** and find the write and notify characteristics.
4. **Subscribe** to the notify characteristic.
5. **Log in**, on the detectors that need it.
6. **Read state**: model, version, settings.
7. **Receive alerts**, by notification or by polling.
8. **Send commands** such as mute, and confirm them from the detector's reply.

## Connection

All of these detectors use Bluetooth LE and hold one phone or client at a time. A first-generation Valentine One needs a plug-in module for it. The TMG laser jammer is the exception: classic Bluetooth with the Serial Port Profile, see [its page](tmg/PROTOCOL.md).

- **Advertising.** Some stop advertising while a client holds the link (Valentine One, Cobra RAD 700i and RAD 480i Inferred). Close phone apps before you test a client.
- **Filter on the service, not only the name.** Names are short and some are shared. The Escort M2 dash cam advertises the Cobra service id but isn't a detector, so a Cobra client also has to skip a device named `M2`. The Cobra DualPro 360 is an Escort 360 class detector that advertises the Cobra service, not the Escort one, so an Escort client that filters on `b5e22de9` misses it.
- **Write and notify.** The Escort, Cobra, Uniden, Radenso DS1, and Valentine One all use one characteristic for client to detector writes and another for detector to client notifications.
- **Notifications don't line up with messages.** A notification can carry half a message, one message, or several. Keep a buffer per link and cut messages out of it by their length or end marker.

| | Escort, Cobra | Uniden, Radenso DS1 | Valentine One |
|---|---|---|---|
| Alerts arrive | notified | notified. DS1: poll them too | notified |
| Keepalive | poll status `F5 01 94` once a second | R8: poll telemetry once a second if no notification arrives | see its page |

The Escort Redline 360c drops an idle link after 30 to 60 seconds. Verified.

## Pairing and bonding

Pairing makes the keys. Bonding stores them, so the next connect can encrypt without pairing again.

| | Needs a bond | How |
|---|---|---|
| Escort Redline 360c, Max 360c Mk II, MaxCam 360c, Max 4 | yes | "Just Works" with Secure Connections |
| Escort Max 360 Mk II, Max 3 | yes | "Just Works" with LE Legacy pairing, no Secure Connections |
| Escort Max 360c | yes | "Just Works". LE Legacy when the phone didn't ask for Secure Connections, and the detector's own response had the SC bit. Whether it does SC when asked is open |
| Cobra RAD 700i | yes | as Escort |
| Cobra RAD 490i | open | the official app logged in with no pairing |
| Cobra RAD 480i | yes | "Just Works" with LE Legacy pairing. Writes before pairing fail with ATT error `0F` |
| Cobra DualPro 360 | yes | "Just Works" with LE Legacy pairing, no Secure Connections |
| Uniden, Radenso DS1 | yes | "Just Works", only while the detector's pairing menu is on |
| Valentine One Gen2 | no | |
| Valentine One Gen1, V1connection LE | open | |
| TMG laser jammer | yes | classic Bluetooth legacy PIN, `1234` on ours |

- A write that needs a bond and doesn't have one fails with ATT error `05` (Insufficient Authentication) or `0F` (Insufficient Encryption). Pair, then try again.
- **Stale bonds are the most common failure.** If one side deleted the bond and the other didn't, the link comes up and then dies. Delete the bond on your side and pair again. The brand pages list each model's symptoms.

## Framing

How a stream of bytes turns into messages.

| | Start | Length | Checksum | End |
|---|---|---|---|---|
| Escort, Cobra `F5` | `F5` | 1 byte, counts the command and data | none | none |
| Escort M2 dash cam | `AA 55` | 2 bytes, little-endian | 16-bit sum | `BB 66` |
| Valentine One ESP | `AA` | 1 byte, counts payload and checksum | 8-bit sum | `AB` |
| Uniden, Radenso DS1 | text | none | none | none |
| ALP laser jammer | header byte, bit 7 set | none, fixed by the header | 7-bit sum | none |
| TMG laser jammer | text, or `AA` for a button | none | none. A button frame repeats its code inverted | CR LF |

### Escort and Cobra `F5` frames (Verified)

```text
F5  len  cmd  data...
```

- `len` counts `cmd` plus data. It doesn't count `F5` or itself. A whole frame is `len + 2` bytes.
- `cmd` always has bit 7 set. Data bytes can too, so don't treat a data byte of `F5` as a new frame when you already know the length.
- Requests and replies use different command bytes. For example, the model request is `91` and the reply is `95`.
- Byte tables on the brand pages count offsets from the `F5`, so `cmd` is at offset 2 and data starts at offset 3.

### Valentine One ESP packets (Verified)

```text
AA  dest  origin  id  len  payload...  checksum  AB
```

- `dest` is `D0` plus a device ID and `origin` is `E0` plus one. The V1 is `0A`. A client usually sends as ID 4, so its packets start `AA DA E4`.
- `len` counts the payload and the checksum.
- Payload bytes can be `AA`, so a lone `AA` isn't proof of a new packet. Accept one only when length, checksum, and `AB` agree.

Example, the V1 Gen2's version reply:

```text
AA D4 EA 02 08 56 34 2E 31 30 33 39 F7 AB
|  |  |  |  |  └─ payload "V4.1039"     |  └─ end
|  |  |  |  └──── len 8 (7 + checksum)  └──── checksum
|  |  |  └─────── id 02, respVersion
|  |  └────────── origin EA: the V1
|  └───────────── dest D4: ID 4, the client that asked
└──────────────── start
```

### Uniden and Radenso DS1 text (Verified)

- Each characteristic value is one whole message: an alert snapshot, a telemetry line, or a reply. There's no length or end marker. Trim trailing NULs and spaces.
- Fields are separated by `&` (slots or groups) and `,` (values). The brand pages number fields from 0 instead of giving byte offsets.
- Commands are `BTreq` + a four-letter code + `:` + arguments, for example `BTreqMUTE:1`. No line ending.
- Alert packets and every R9w packet are longer than 20 bytes, so ask for a bigger MTU.

### Escort M2 dash cam

`AA 55`, a 16-bit little-endian length, the command, data, a 16-bit sum, and `BB 66`. See [the M2 page](escort/M2.md#frame-format-verified).

## Reading a reference entry

Every brand page has a Message reference section. Each message gets:

- **Direction**: phone to detector, or detector to phone.
- **A byte table**: Offset, Size, Field, and Values/meaning. Binary protocols count offsets from the first byte of the frame. Text protocols give a character offset for fixed parts and a field number for separated parts.
- **A real hex or text example** with an annotated decode. Every example was captured from a real detector. Where none exists yet, the entry says "No captured example yet" and the gap is listed in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md). Captured login bytes are left out on purpose.

The same examples, with their sources and expected decodes, are in `test-vectors/<brand>.yaml`. `pytest` runs each brand's decoder in `clients/<brand>/` against them.

Example, the Cobra RAD 490i's mute echo:

```text
F5 02 9E 01
|  |  |  └─ data: 01 = muted
|  |  └──── cmd 9E
|  └─────── len 2 (cmd + 1 data byte)
└────────── start
```

## Checksums

- **Escort and Cobra `F5`:** no checksum. A wrong length is the only error you can catch, so check that the command byte has bit 7 set and the length fits.
- **Valentine One ESP:** low 8 bits of the sum of every byte from `AA` to the last payload byte. Drop one byte and resync when it doesn't match.
- **Escort M2:** plain 16-bit sum of the command and data, little-endian.
- **Uniden and Radenso DS1:** none. Every Uniden command gets `RDrespACK` or `RDrespNAK`. The DS1 sent no reply text to lockout or setting writes. Mute writes got `RDrespACK` and `RDrptMUTE` to one client and nothing to another. Verified.
- **ALP:** the last byte is the sum of every earlier byte, AND `7F`. Every other byte after the header is below `80`. Verified. See [the ALP page](alp/PROTOCOL.md#framing-on-the-data-characteristic-verified).

## Login and authentication

Some detectors want proof that the client is an approved app before they'll take settings writes.

| | Login | Notes |
|---|---|---|
| Escort, Cobra | two-way challenge and response | details below |
| Uniden, Radenso DS1 | none | the bond is the only gate |
| Valentine One | none | |
| ALP laser jammer | a PIN | the ALP sends nothing until it gets one. PIN bytes withheld |
| TMG laser jammer | none past pairing | the pairing PIN is the only gate |

### Escort and Cobra login (Verified)

This is between your app and the detector. It has nothing to do with a Drive Smarter or Escort account, and you [don't need one](escort/PROTOCOL.md#no-escort-account-needed).

Both sides challenge each other. The order:

1. You send your challenge `A3`.
2. The detector answers it with `A2`.
3. You send `A5`. Every capture so far shows it as `F5 02 A5 00`, on Escort and Cobra models alike. Never `F5 01 A5`.
4. The detector sends its challenge `A1`.
5. You answer it with `A4`.
6. The detector sends `F5 02 A3 00`: accepted.

Your `A3` and `A4` and the detector's `A1` and `A2` each carry 10 data bytes. The detector's `A3` carries one status byte. An `A4` from the detector after your `A6` is a connection delay reply (`F5 03 A4 05 00`), not a login frame. The reference clients take the login as a module you supply.

### Computing the login answers

The answer to a challenge is the same 64 bits, encrypted with XTEA. Verified on the Redline 360c and the Cobra RAD 700i, in both directions.

- **Cipher:** XTEA with 35 rounds and a delta of `0xF160A3D8`, not the usual 32 rounds and `0x9E3779B9`.
- **Packing:** the 64 bits travel as 10 bytes of 7 bits each, lowest bits first. The first 32-bit word fills bytes 0 to 3 and the low 4 bits of byte 4. The second word starts at bit 4 of byte 4. Byte 9 holds only the last bit.
- **Your `A3`:** 64 random bits, packed the same way.
- **Your `A4`:** unpack the detector's `A1`, encrypt it, and pack the result.
- **Checking the detector's `A2`:** unpack your own `A3`, encrypt it, and compare. This is optional.
- **Two key sets:** Bluetooth LE detectors use one key for your `A4` and another for the detector's `A2`.

This repo doesn't carry the keys. They're public in [esclib's `Crypto.java`](https://github.com/qoq/esclib.github.io/blob/d7cf1ede44e78c2219e8f12f573024b2915f65c6/src/com/qoq/esclib/Crypto.java), by qoq, along with working code. Your `A4` uses `BLE_SMARTCORD_KEYS`, and the detector's `A2` uses `BLE_SMARTPHONE_KEYS`. esclib checks `A2` with the first set, which doesn't match these detectors. esclib is AGPL-3.0, so read its license before you copy code from it.

Brand differences:

- When `A1` arrives depends on the model. The RAD 490i and MaxCam 360c wait for your `A5`. The Max 4 and Redline 360c send it right after their first `A2`, or even before it. The RAD 480i sends it on its own before you send anything, and repeats it every 1.3 to 2 seconds until answered. Accept `A1` at any point after your `A3`.
- Escort detectors can send `F5 02 A3 01` and a new `A1` during the login. `A3 01` means the login isn't finished. Answer the `A1`, and `F5 02 A3 00` follows. Whether it happens can differ from one session to the next on the same model, so handle both. Verified.
- With a third-party client, the Max 4 sends a new `A1` about every 7.5 seconds for the whole session. Answer each one. It doesn't do this with the official app.
- **Always finish the login.** A Redline 360c that saw a session with no login refused the same client for over ten minutes.

## Confirming a command

Don't trust a write until the detector answers.

- **Echo.** Escort and Cobra echo mute frames (`9E`) and answer setting writes with the new value (`8A`). The Valentine One echoes your own requests back with your origin, so ignore frames from your own ID.
- **Done reply.** Uniden answers `RDrespACK` or `RDrespNAK`, then a report with `1` done or `0` refused. The R4w, R8w, and R9w send `BTdnGDEND` for mute, and the R4w and R9w send `BTdnSDEND` for lockout. The R4 and R8 send `RDrptMUTE` and `RDrptMMEM` instead. A setting change ends with `BTdnSDSTR:1` on the R8w and `RDrptSETC:1` on the R4 and R8. Accept both forms on every model. **All of these arrive only as notifications on the Response characteristic `5987b4ef`, so turn on notify for it before the first command.** Without it the commands still work and you never see a reply. Verified on the R4. The DS1 sends no reply text to a lockout or a setting write, and answered mute writes for one client and not another, so read the alert slot or Settings 1. Verified.
- **State.** The status byte or alert record shows the result, for example the Cobra band byte showing a lockout, Uniden alert field 7, or the Valentine One's soft mute and MUTE LED bits.
- **No reply at all.** The M2 dash cam doesn't confirm a setting write beyond the ATT Write Response. Read the value back.
- **The detector's own buttons win.** Wait for the echo or the status before you show a change.

## Units and encodings

- **Frequencies** are in MHz. Escort and Cobra pack them into 2 + 7 + 7 bits. See the Escort page.
- **Strength** scales differ by model: 0 to 31, or steps of 6 up to 30.
- **Direction** is missing on some models. Treat a missing arrow as unknown, never as front.
- **Laser has no direction on the Escort Max 360c and Max 360 Mk II.** Their laser records carry a fixed arrow value while the unit lights all arrows. Show laser with no arrow.

## Where to go next

- [Escort](escort/PROTOCOL.md), [Cobra](cobra/PROTOCOL.md), [Uniden](uniden/PROTOCOL.md), [Radenso DS1](radenso-ds1/PROTOCOL.md), [Valentine One](valentine-one/PROTOCOL.md).
- Valentine One Gen1 through a module: [Valentine One Gen1](valentine-one/GEN1.md).
- Laser jammers: [AntiLaser Priority (ALP)](alp/PROTOCOL.md), [TMG (partial)](tmg/PROTOCOL.md).
- Not Bluetooth: [Escort M2 dash cam](escort/M2.md), [Uniden settings files](uniden/SETTINGS-FILE.md), [Uniden R3 and R7 firmware files](uniden/FIRMWARE.md).
- Reference code and test vectors: see the [README](README.md#quick-start).
- What I don't know yet, including messages with no captured example yet: [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md).
