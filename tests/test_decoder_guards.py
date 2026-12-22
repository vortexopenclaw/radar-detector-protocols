"""Escort and Cobra decoders on broken or unusual input.

The frames here are made up on purpose to test the guards. Real frames go in test-vectors.
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ESCORT = load("escort_guard_decoder", "clients/escort/decoder.py")
COBRA = load("cobra_guard_decoder", "clients/cobra/decoder.py")
BOTH = [ESCORT, COBRA]


def h(s):
    return bytes.fromhex(s.replace(" ", ""))


@pytest.mark.parametrize("mod", BOTH)
def test_zero_length_is_skipped(mod):
    buf = mod.FrameBuffer()
    assert buf.feed(h("F5 00 F5 02 9E 01")) == [h("F5 02 9E 01")]
    assert not buf.buf


@pytest.mark.parametrize("mod", BOTH)
def test_status_with_no_byte_is_rejected(mod):
    with pytest.raises(ValueError):
        mod.decode(h("F5 01 99"))


@pytest.mark.parametrize("mod", BOTH)
def test_odd_pair_list_is_rejected(mod):
    with pytest.raises(ValueError):
        mod.decode(h("F5 04 8A 01 02 03"))


def test_escort_incomplete_long_record_is_rejected():
    with pytest.raises(ValueError):
        ESCORT.decode(h("F5 05 A9 56 3C 29 1E"))


def test_escort_unknown_combined_suffix_kept_raw():
    out = ESCORT.decode(h("F5 04 99 03 55 00"))
    assert out["status"] == 3 and out["alert_frame"] == "55" and out["data"] == "00"
    assert "alerts" not in out


def test_escort_short_record_keeps_bit5():
    live = ESCORT.decode(h("F5 05 82 56 3C 29 1E"))["alerts"][0]
    clear = ESCORT.decode(h("F5 05 82 56 3C 09 1E"))["alerts"][0]
    assert live["bit5"] and not clear["bit5"]
    assert live["mhz"] == clear["mhz"] == 24150


def test_escort_photo_record_with_high_bit_is_skipped():
    out = ESCORT.decode(h("F5 06 A9 DC 3C 61 49 20"))
    assert out["alerts"] == [] and out["invalid"] == 1


def test_cobra_combined_status_keeps_records():
    out = COBRA.decode(h("F5 07 99 03 82 74 0E 32 1E"))
    assert out["status"] == 3 and out["alert_frame"] == "82"
    assert [(a["band"], a["mhz"]) for a in out["alerts"]] == [("Ka", 34676)]


def test_cobra_empty_combined_status_is_an_empty_list():
    assert COBRA.decode(h("F5 03 99 03 82"))["alerts"] == []


def test_cobra_high_bit_radar_record_is_skipped():
    out = COBRA.decode(h("F5 09 82 AE 05 00 01 56 3C 29 1E"))
    assert [a["band"] for a in out["alerts"]] == ["K"] and out["invalid"] == 1


def test_cobra_laser_record_is_not_checked_for_bit_7():
    out = COBRA.decode(h("F5 05 82 82 01 38 1F"))
    assert out["alerts"][0]["band"] == "Laser" and "invalid" not in out
