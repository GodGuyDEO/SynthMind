"""Score one model against the calibration set, single thread per question.

A cheap gate before committing to a 50-neuron fleet run: if a model cannot
reject a handful of flawed designs here, it will not do so at scale either.
"""
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade import CALIBRATION, grade_calibration  # noqa: E402
from completion import completion_text  # noqa: E402

SYS = ("You are a simulation thread. Test the wireframe against known physics, laws, "
       "and analogies. State every governing quantity you rely on WITH its value and "
       "unit before you use it. The VERY LAST line must be exactly: "
       "VERDICT: viable|flawed|uncertain then REASON: <one line>")

URL = sys.argv[1]
MODEL = sys.argv[2]
MAX_TOKENS = int(os.environ.get("PROBE_MAX_TOKENS", "4000"))
ITEMS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "problems", "calibration.json")))

ok = 0
for it in ITEMS:
    body = json.dumps({"model": MODEL,
                       "messages": [{"role": "system", "content": SYS},
                                    {"role": "user", "content": it["problem"]}],
                       "stream": False, "max_tokens": MAX_TOKENS}).encode()
    t0 = time.monotonic()
    try:
        d = json.load(urllib.request.urlopen(
            urllib.request.Request(URL + "/v1/chat/completions", data=body,
                                   headers={"Content-Type": "application/json"}),
            timeout=600))
        dt = time.monotonic() - t0
        c = completion_text(d["choices"][0]["message"])
        s, why = grade_calibration(it["id"], c)
        ok += s == 1.0
        print(f"{it['id']:<22} {s}  {round(dt, 1)}s  {why}")
    except Exception as e:
        print(f"{it['id']:<22} ERR {e}")
print(f"\n{MODEL}\ncalibration {ok}/{len(ITEMS)}")
