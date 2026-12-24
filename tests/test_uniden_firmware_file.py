"""The firmware file reader, on a made-up file. No Uniden firmware is stored in this repo."""
import importlib.util
import struct
from pathlib import Path

import pytest

P = Path(__file__).resolve().parents[1] / "clients" / "uniden" / "firmware_file.py"
S = importlib.util.spec_from_file_location("firmware_file", P)
fw = importlib.util.module_from_spec(S)
S.loader.exec_module(fw)


def build(model=3):
    ui, radar, gps = (bytes([n]) * 600 for n in (1, 2, 3))
    cam = struct.pack("<ffBBBBHH", 47.5, -122.25, 1, 35, 1, 2, 180, 0xFFFF)
    out = struct.pack("<III", len(ui) | 1 << 24, len(radar), len(gps)) + b"SNDD" + struct.pack("<II", 12, 32)
    for name, body, ver in (("MAI", ui, 166), ("DSP", radar, 222), ("SUB", gps, 122)):
        full = body.ljust(fw.padded(len(body)), b"\xff")
        out += fw.encode(full, fw.SHIFT[name]) + struct.pack("<H", model << 10 | ver) + b"DRSW" + name.encode()
    out += bytes(32) + b"DRSWSDB"
    db = fw.encode(cam.ljust(512, b"\xff"), 210) + fw.encode(struct.pack("<I", 1), 210) + struct.pack("<I", 20260101) + b"LRDB"
    return out + b"GPSD" + struct.pack("<II", 12, len(db)) + db + b"DRSWGDB" + b"NMGF" + struct.pack("<II", 0, 100)


def test_round_trip():
    data = bytes(range(256))
    assert fw.swap(fw.swap(data)) == data
    for shift in (182, 183, 184, 210):
        assert fw.encode(fw.decode(data, shift), shift) == data


def test_blocks_and_versions():
    b = fw.blocks(build())
    assert [x["name"] for x in b] == ["MAI", "DSP", "SUB", "SDB", "GDB"]
    assert [(x["model"], x["version"]) for x in b[:3]] == [(3, 166), (3, 222), (3, 122)]
    assert fw.read(build(), b[0])[:600] == b"\x01" * 600


def test_unknown_model_is_not_decoded():
    d = build(model=24)
    assert fw.read(d, fw.blocks(d)[0]) is None


def test_cameras():
    d = build()
    date, rows = fw.cameras(d, fw.blocks(d)[-1])
    assert date == 20260101 and len(rows) == 1
    assert (rows[0]["lat"], rows[0]["speed"], rows[0]["heading"]) == (47.5, 35, 180)


@pytest.mark.parametrize("cut", [4, 700, 2000])
def test_damaged_files_are_refused(cut):
    with pytest.raises((ValueError, struct.error)):
        fw.blocks(build()[:cut])
