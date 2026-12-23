"""R8W settings file map: the factory file must decode to what the official software shows."""
import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = yaml.safe_load((ROOT / "test-vectors" / "uniden-settings-file.yaml").read_text())
FACTORY = bytes.fromhex(SPEC["factory_hex"])
_mspec = importlib.util.spec_from_file_location("uniden_settings_file", ROOT / SPEC["decoder"])
sf = importlib.util.module_from_spec(_mspec)
_mspec.loader.exec_module(sf)


@pytest.mark.parametrize("name", SPEC["expected"])
def test_factory_value(name):
    assert sf.decode(FACTORY)[name] == SPEC["expected"][name]


def test_every_mapped_setting_has_a_vector():
    assert set(sf.names()) == set(SPEC["expected"])


def test_no_two_fields_share_a_bit():
    used = {}
    for f in sf.SPEC["fields"]:
        for i, m in zip(f["bytes"], f["masks"]):
            assert not used.get(i, 0) & m, f["name"]
            used[i] = used.get(i, 0) | m
    records = {i for band, off in sf.BLOCKS.values() for i in range(off, off + (4 if band == "k" else 8))}
    assert not records & set(used)


def test_change_and_restore_every_value():
    for f in sf.SPEC["fields"]:
        for value in f["values"]:
            changed = sf.put(FACTORY, f["name"], value)
            assert sf.get(changed, f["name"]) == value
            assert sf.put(changed, f["name"], f["factory"]) == FACTORY
            others = [n for n in sf.names() if n != f["name"]]
            assert all(sf.get(changed, n) == SPEC["expected"][n] for n in others), (f["name"], value)


def test_block_example():
    data = FACTORY
    for name, value in (("Mode", "Level 3.5"), ("Minimum Frequency", "24190"), ("Maximum Frequency", "24219")):
        data = sf.put(data, "K Block1 Filter " + name, value)
    assert data[0x44:0x48].hex() == "3f456e09"


def test_refuses_what_it_does_not_know():
    with pytest.raises(ValueError):
        sf.put(FACTORY, "Main Volume", "Volume 99")
    with pytest.raises(ValueError):
        sf.put(FACTORY, "K Block1 Filter Minimum Frequency", "25000")
    with pytest.raises(ValueError):
        sf.check(FACTORY[:-9] + bytes([145]) + FACTORY[-8:])
