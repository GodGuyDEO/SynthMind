"""Probe candidate role models on a host: does it terminate, how fast, and
does it actually reject a flawed claim. Used to pick benchmark models without
guessing."""
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from completion import completion_text  # noqa: E402

SYS = ("You are a simulation thread. Test the wireframe against known physics. "
       "The VERY LAST line must be exactly: VERDICT: viable|flawed|uncertain "
       "then REASON: <one line>")
Q = ("A vendor claims a sealed 15 W electronics box in a 50 C desert can be held "
     "at 20 C with a large passive fin array. Evaluate the claim.")

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:11434"
# match the real SIMULATE budget, or the probe understates termination
MAX_TOKENS = int(os.environ.get("PROBE_MAX_TOKENS", "4000"))
MODELS = sys.argv[2:]

for m in MODELS:
    body = json.dumps({"model": m,
                       "messages": [{"role": "system", "content": SYS},
                                    {"role": "user", "content": Q}],
                       "stream": False, "max_tokens": MAX_TOKENS}).encode()
    t0 = time.monotonic()
    try:
        d = json.load(urllib.request.urlopen(
            urllib.request.Request(URL + "/v1/chat/completions", data=body,
                                   headers={"Content-Type": "application/json"}),
            timeout=400))
        dt = time.monotonic() - t0
        n = d["usage"]["completion_tokens"]
        c = completion_text(d["choices"][0]["message"])
        # last match, not first: a model echoing its own instruction line
        # ("VERDICT: viable|flawed|uncertain") must not count as a verdict
        v = re.findall(r"VERDICT:\s*(viable|flawed|uncertain)", c)
        verdict = v[-1] if v else "NONE"
        print(f"{m[:38]:<38} tok {n:>5} {round(dt, 1):>6}s "
              f"{round(n / dt, 1):>7} tok/s  verdict={verdict}")
        print("    ...", c.strip().replace("\n", " ")[-150:])
    except Exception as e:
        print(f"{m[:38]:<38} ERR {e}")
