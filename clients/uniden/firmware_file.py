"""Read Uniden R3 and R7 firmware files: list the blocks, decode the readable ones, and encode them back.

Usage: python firmware_file.py FILE.bin            list the blocks
       python firmware_file.py FILE.bin OUTDIR     also write the decoded blocks

This never talks to a detector. See uniden/FIRMWARE.md for the format and the risks.
"""
import struct
import sys
from pathlib import Path

MODELS = {3: "R3", 7: "R7"}
SHIFT = {"MAI": 182, "DSP": 184, "SUB": 183}      # UI, radar, GPS
CAMERA_SHIFT = {b"LRDB": 210}                     # US and Canada camera database


def swap(data):
    """Swap 2-bit pairs inside each 4 bytes. Doing it twice gives the original back."""
    if len(data) % 4:
        raise ValueError("length must be a multiple of 4")
    out = bytearray(len(data))
    for i in range(0, len(data), 4):
        for r in range(4):
            for c in range(4):
                out[i + r] |= (data[i + c] >> 2 * r & 3) << 2 * c
    return bytes(out)


def decode(data, shift):
    return bytes((b - shift) & 255 for b in swap(data))


def encode(data, shift):
    return swap(bytes((b + shift) & 255 for b in data))


def padded(length):
    return (length // 512 + 1) * 512


def blocks(data):
    """Every block as a dict: name, offset, length, model, version. Raises ValueError on an unknown layout."""
    out, pos = [], 12

    def end(at, name):
        if data[at:at + 7] != b"DRSW" + name.encode():
            raise ValueError("expected the end of %s at 0x%x" % (name, at))
        return at + 7

    def code(name, at, length):
        size = padded(length)
        if at + size + 9 > len(data):
            raise ValueError("%s runs past the end of the file" % name)
        word = struct.unpack_from("<H", data, at + size)[0]
        out.append({"name": name, "offset": at, "length": size, "model": word >> 10, "version": word & 1023})
        return end(at + size + 2, name)

    if len(data) < 12:
        raise ValueError("too short")
    first, dsp, sub = struct.unpack_from("<III", data)
    sound = 0
    if first >> 24 & 1:
        if data[12:16] != b"SNDD":
            raise ValueError("no sound header")
        sound, pos = struct.unpack_from("<I", data, 20)[0], 24
    for name, length in (("MAI", first & 0xFFFFFF), ("DSP", dsp), ("SUB", sub)):
        if length:
            pos = code(name, pos, length)
    if sound:
        out.append({"name": "SDB", "offset": pos, "length": sound})
        pos = end(pos + sound, "SDB")
    while pos < len(data):
        tag = data[pos:pos + 4]
        length = struct.unpack_from("<I", data, pos + 8)[0]
        if tag == b"NMGF":
            break
        at = pos + 12
        if tag[3:] in (b"I", b"S", b"P") and tag[:2] in (b"ST", b"N2", b"N3"):
            pos = code(tag[:3].decode(), at, length)
        elif tag in (b"GPSD", b"GASD", b"STSD", b"SUSD"):
            name = {b"GPSD": "GDB", b"GASD": "GAE"}.get(tag) or tag[:3].decode()
            out.append({"name": name, "offset": at, "length": length})
            pos = end(at + length + (2 if tag in (b"GASD", b"SUSD") else 0), name)
        else:
            raise ValueError("unknown block %r at 0x%x" % (tag, pos))
    return out


def read(data, block):
    """The decoded block, or None when its format isn't known."""
    raw = data[block["offset"]:block["offset"] + block["length"]]
    if block["name"] in SHIFT and block.get("model") in MODELS:
        return decode(raw, SHIFT[block["name"]])
    return None


def cameras(data, block):
    """The camera database as (date, records). Each record is a dict."""
    raw = data[block["offset"]:block["offset"] + block["length"]]
    shift = CAMERA_SHIFT.get(raw[-4:])
    if block["name"] != "GDB" or shift is None:
        raise ValueError("not a readable camera database")
    count = struct.unpack("<I", decode(raw[-12:-8], shift))[0]
    date = struct.unpack("<I", raw[-8:-4])[0]
    body = decode(raw[:-12], shift)
    if count * 16 > len(body):
        raise ValueError("record count doesn't fit")
    keys = ("lat", "lon", "type", "speed", "direction", "category", "heading", "reserved")
    return date, [dict(zip(keys, struct.unpack_from("<ffBBBBHH", body, i * 16))) for i in range(count)]


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    d = Path(sys.argv[1]).read_bytes()
    for b in blocks(d):
        text = read(d, b)
        print("%-4s offset 0x%06x length %8d %s" % (b["name"], b["offset"], b["length"],
              "model %s version %d%s" % (MODELS.get(b["model"], b["model"]), b["version"], "" if text else ", not readable") if "model" in b else ""))
        if text and len(sys.argv) == 3:
            Path(sys.argv[2]).mkdir(parents=True, exist_ok=True)
            (Path(sys.argv[2]) / (b["name"] + ".bin")).write_bytes(text)
