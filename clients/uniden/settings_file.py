"""Read an Uniden R8w settings file (.bin) and build a changed copy. No detector or Bluetooth code.

The map is uniden/settings-file.yaml, for the R8w with UI firmware 144. Needs PyYAML.
A built file changes only the masked bits. Values that were never seen are refused.

    python clients/uniden/settings_file.py my-settings.bin
"""
import sys
from pathlib import Path

import yaml

SPEC = yaml.safe_load((Path(__file__).resolve().parents[2] / "uniden" / "settings-file.yaml").read_text())
FIELDS = {f["name"]: f for f in SPEC["fields"]}
BLOCKS = {}
for _band in ("k", "ka"):
    for _name, _off in SPEC["blocks"][_band]["offsets"].items():
        BLOCKS[_name] = (_band, _off)
# sub-field: (bit position, width) in one little-endian integer. Ka records are 64 bits.
LAYOUT = {
    "k": {"max": (0, 9), "min": (9, 9), "level": (18, 8), "direction": (26, 2), "mode": (28, 3)},
    "ka": {"max": (0, 12), "min": (12, 12), "level": (24, 8), "direction": (58, 2), "mode": (60, 3)},
}
SUFFIX = {
    " Filter Mode": "mode",
    " Filter Direction": "direction",
    " Filter Minimum Frequency": "min",
    " Filter Maximum Frequency": "max",
}


def check(data):
    """Raise ValueError unless this is an R8w file with the mapped firmware."""
    if len(data) != SPEC["file_length"] or data[:4] != b"USET" or data[-7:] != b"USERSET":
        raise ValueError("not an R8w settings file")
    if int.from_bytes(data[4:8], "little") != 12 or int.from_bytes(data[8:12], "little") != len(data) - 21:
        raise ValueError("unexpected header")
    if data[-9] != SPEC["ui_firmware"] or data[-8] != 0x70:
        raise ValueError("mapped for R8w UI firmware %d only" % SPEC["ui_firmware"])


def _split(name):
    for suffix, part in SUFFIX.items():
        if name.endswith(suffix) and name[: -len(suffix)] in BLOCKS:
            return name[: -len(suffix)], part
    return None, None


def _record(data, block):
    band, off = BLOCKS[block]
    size = 4 if band == "k" else 8
    return band, off, size, int.from_bytes(data[off : off + size], "little")


def _bits(record, band, part):
    pos, width = LAYOUT[band][part]
    return record >> pos & (1 << width) - 1


def get(data, name):
    """The value of one setting as the official software shows it, or None if the bits aren't known."""
    block, part = _split(name)
    if block:
        band, _, _, record = _record(data, block)
        raw = _bits(record, band, part)
        if part in ("min", "max"):
            return str(SPEC["blocks"][band]["base_mhz"] + raw)
        if part == "direction":
            return next((k for k, v in SPEC["blocks"]["direction"].items() if v == raw), None)
        mode = next((k for k, v in SPEC["blocks"]["mode"].items() if v == raw), None)
        if mode != "Level":
            return mode
        level = _bits(record, band, "level")
        return next(("Level " + k for k, v in SPEC["blocks"]["level"].items() if v == level), None)
    f = FIELDS[name]
    raw = [data[i] & m for i, m in zip(f["bytes"], f["masks"])]
    return next((k for k, v in f["values"].items() if (v if isinstance(v, list) else [v]) == raw), None)


def put(data, name, value):
    """A copy of data with one setting changed."""
    check(data)
    out = bytearray(data)
    block, part = _split(name)
    if block:
        band, off, size, record = _record(data, block)
        spec, changes = SPEC["blocks"], {}
        if part in ("min", "max"):
            changes[part] = int(value) - spec[band]["base_mhz"]
            if not 0 <= changes[part] < 1 << LAYOUT[band][part][1]:
                raise ValueError("%s: %s MHz is out of range" % (name, value))
        elif part == "direction":
            changes[part] = spec["direction"][value]
        elif value.startswith("Level "):
            changes = {"mode": 0, "level": spec["level"][value[6:]]}
        else:
            changes[part] = spec["mode"][value]
        for key, raw in changes.items():
            pos, width = LAYOUT[band][key]
            record = record & ~(((1 << width) - 1) << pos) | raw << pos
        out[off : off + size] = record.to_bytes(size, "little")
        return bytes(out)
    f = FIELDS[name]
    if value not in f["values"]:
        raise ValueError("%s: %r is not a known value" % (name, value))
    raw = f["values"][value]
    for i, m, v in zip(f["bytes"], f["masks"], raw if isinstance(raw, list) else [raw]):
        out[i] = out[i] & ~m & 0xFF | v
    return bytes(out)


def names():
    """Every mapped setting name."""
    return list(FIELDS) + [b + s for b in BLOCKS for s in SUFFIX]


def decode(data):
    """Every mapped setting as {name: value}."""
    check(data)
    return {n: get(data, n) for n in names()}


if __name__ == "__main__":
    for key, val in decode(Path(sys.argv[1]).read_bytes()).items():
        print("%s: %s" % (key, val))
