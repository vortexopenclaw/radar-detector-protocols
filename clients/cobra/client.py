"""Minimal Cobra RAD 700i, RAD 490i, and RAD 480i client: connect, log in, subscribe, print alerts.

    pip install bleak
    python client.py --auth my_auth.py

The login needs an answer only you can supply. This repo doesn't publish how the
answers are computed. Pass a module that defines:

    make_challenge() -> bytes   # 10 data bytes for your A3
    answer(challenge) -> bytes  # 10 data bytes for your A4, from the detector's A1

The RAD 480i needs a bond first. The DualPro 360 is an Escort 360 class detector with a
different login order and the long `A9` alerts, so this client skips it.

Without it the client stops before connecting, because a session that skips the
login can leave a detector refusing your client for minutes.
"""
import argparse
import asyncio
import importlib.util
import sys
from pathlib import Path

from bleak import BleakClient, BleakScanner

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decoder as dec  # noqa: E402


def load_auth(path):
    spec = importlib.util.spec_from_file_location("cobra_auth", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def find():
    def is_cobra(d, adv):
        name = adv.local_name or d.name or ""
        if not name:  # can't tell a RAD from a DualPro 360 or an M2 without the name
            return False
        if name == "M2":  # Escort M2 dash cam advertises the Cobra service. Not a detector.
            return False
        if name.startswith("DualPro"):  # Escort 360 class, A9 alerts and its own login order. Not supported here.
            return False
        return name.startswith("RAD ") or dec.SERVICE_UUID in adv.service_uuids
    return await BleakScanner.find_device_by_filter(is_cobra, timeout=15)


async def main(auth):
    dev = await find()
    if not dev:
        sys.exit("no Cobra detector found")
    print("connecting to", dev.name, dev.address)
    frames = asyncio.Queue()
    buf = dec.FrameBuffer()

    pulse_rate = False  # only the RAD 700i sends a real laser pulse rate. Until the model is known, show presence

    async with BleakClient(dev) as client:
        if not client.services.get_characteristic(dec.RX_UUID):
            sys.exit("no F5 characteristics. Not a detector")
        await client.start_notify(dec.RX_UUID, lambda _, data: [frames.put_nowait(f) for f in buf.feed(bytes(data))])

        async def send(fr):
            await client.write_gatt_char(dec.TX_UUID, fr, response=True)

        async def wait_for(cmd, timeout=10):
            # One deadline for the whole wait, so unrelated frames can't keep it going
            deadline = asyncio.get_running_loop().time() + timeout
            while True:
                left = deadline - asyncio.get_running_loop().time()
                fr = await asyncio.wait_for(frames.get(), max(left, 0))
                if fr[2] == cmd:
                    return fr

        # Login: your A3, their A2, your A5, their A1, your A4, then F5 02 A3 00.
        await send(dec.frame(0xA3, *auth.make_challenge()))
        await wait_for(0xA2)
        await send(dec.frame(0xA5, 0x00))
        a1 = await wait_for(0xA1)
        await send(dec.frame(0xA4, *auth.answer(a1[3:])))
        if not dec.decode(await wait_for(0xA3))["accepted"]:
            sys.exit("login refused")
        print("logged in")

        await send(dec.frame(0x91))  # model, reply 95

        async def poll():
            while True:
                await send(dec.frame(0x94))  # status, about once a second
                await asyncio.sleep(1)

        poller = asyncio.create_task(poll())

        async def next_frame():
            # Stop if the poller fails, for example on a lost link, instead of waiting forever
            get = asyncio.ensure_future(frames.get())
            await asyncio.wait({get, poller}, return_when=asyncio.FIRST_COMPLETED)
            if not get.done():
                get.cancel()
                poller.result()
            return get.result()

        try:
            while True:
                try:
                    msg = dec.decode(await next_frame())
                except ValueError as e:
                    print("skipped:", e)
                    continue
                if msg["type"] == "model":
                    print("model", msg["name"])
                    pulse_rate = msg["name"] == "RAD 700i"
                elif "alerts" in msg:
                    if not msg["alerts"] and not msg.get("invalid"):
                        print("all clear")
                    for a in msg["alerts"]:
                        note = " (suppressed)" if a["suppressed"] else ""
                        if a["band"] == "Laser" and not pulse_rate:
                            print("%-6s present%s" % (a["band"], note))
                            continue
                        value = "%d pps" % a["pps"] if "pps" in a else "%d MHz" % a["mhz"]
                        print("%-6s %-10s strength %2d%s" % (a["band"], value, a["strength"], note))
                elif msg["type"] in ("mute_echo", "button"):
                    print(msg)
        finally:
            poller.cancel()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--auth", required=True, help="Python file with make_challenge() and answer()")
    asyncio.run(main(load_auth(ap.parse_args().auth)))
