#!/usr/bin/env python3
"""
Fills "wear" in tools/guide-data.json from the live calculator API, so the
clothing guide and /calculator/ give the same kit for the same thermometer
reading. The temperature is the air, not the feels-like: the API takes the
wind chill off at 5 mph itself. Only kit labels are kept, never a score.

    python3 tools/fetch_wear.py && python3 tools/build_guides.py
"""
import json
import pathlib
import subprocess
import time

DATA = pathlib.Path(__file__).resolve().parent / "guide-data.json"
API = "https://api.arcpace.app/v1/calc"


def dew(t):
    return min(t - 10, 55)


wear = []
for t in range(0, 95, 5):
    # The guide's "Check your exact weather" links open the calculator on these same inputs.
    url = f"{API}?temp={t}&dew={dew(t)}&wind=5&sky=sun&precip=none&pace=600"
    a = json.loads(subprocess.check_output(["curl", "-sf", url]))
    wear.append({"tempF": t, "dewF": dew(t), "items": a["wear"]})
    time.sleep(2.2)  # the API's rate limit

d = json.loads(DATA.read_text())
d["wear"] = wear
DATA.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
