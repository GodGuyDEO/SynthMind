"""M6 verdict auditor: bias-paired prune gate, run on fast devices.

The generator (which may be slow/weak) has decided to discard a thread. Before
the prune becomes terminal, TWO differently-biased fast models get one appeal.
The prune stands only on CONSENSUS unsound -- the same agreement-dominated rule
the meta-debugger already established (fact #88), because single-arm verdicts
are prompt-dependent and not trustworthy (E3 live finding).

Why two arms: a live A/B with a single auditor that was the SAME model as the
simulator confirmed 11 of 13 prunes -- a same-tier auditor agrees with itself
and buys nothing. The bias gap is where the information is.

Why only at the prune gate: healthy resolutions cost a generation each for no
new information. The defect is prune-bound threads; the fast device's idle
capacity is free, so the audit is opportunistic and bounded.
"""
import asyncio
import re

from .prompts import bound_content

# The auditor runs on 2048-token slots: system + trace + 300 output must fit.
# 2400 chars is ~600 tokens of trace, which still carries the SEED idea, the
# wireframe and the verdict being appealed.
AUDIT_CHARS = 2400

AUDITOR_SYSTEM = (
    "You are the AUDITOR. A weaker reasoning thread is about to be discarded. "
    "Re-read its premise, logic and simulation and judge whether the discard "
    "is justified. Be demanding but fair: a genuine flaw stands; an artifact "
    "of the weak model's phrasing does not. If the thread is salvageable, say "
    "how. The VERY LAST line must be exactly: "
    "VERDICT: sound|unsound|fix then REASON: <one line> "
    "and when the verdict is fix, also FIX: <one line remedy>. "
    "Here 'unsound' means: DISCARD THIS THREAD. It says nothing about "
    "whether the original brief is satisfiable - keep the two separate.")


def parse_audit(text):
    clean = text.replace("*", "")
    m = re.findall(r"VERDICT\s*:\s*(\w+)", clean, re.IGNORECASE)
    v = re.sub(r"[^a-z]", "", m[-1].lower()) if m else "uncertain"
    # Accept BOTH vocabularies. A rename that rejected the old words mapped
    # them to 'uncertain' == rescue; 29/29 rescues cut calibration 96->90.
    # This parser only sees AUDITOR_SYSTEM responses, never worker output,
    # so the legacy meanings are unambiguous here.
    v = {"sound": "keep", "unsound": "drop",
         "keep": "keep", "drop": "drop"}.get(v, v)
    if v not in ("drop", "keep", "fix"):
        v = "uncertain"
    f = re.findall(r"FIX\s*:\s*(.*)", clean, re.IGNORECASE)
    return {"verdict": v, "fix": f[-1].strip() if f else ""}


def audit_decision(harsh, lenient):
    """Agreement-dominated (fact #88): prune only when BOTH arms vote to drop
    the thread. Any disagreement -> rescue (the flaw is not confirmed)."""
    if harsh.get("verdict") == "drop" and lenient.get("verdict") == "drop":
        return "prune"
    return "rescue"


class AuditPool:
    """Two bias-paired fast-device auditors with bounded dispatch."""

    def __init__(self, harsh, lenient, max_concurrent=4):
        self.harsh = harsh
        self.lenient = lenient
        self._sem = asyncio.Semaphore(max_concurrent)
        self.audits = 0

    async def _verdict(self, backend, thread, problem):
        msgs = [{"role": "system", "content": AUDITOR_SYSTEM},
                {"role": "user", "content":
                    f"PROBLEM: {problem}\nTHREAD:\n"
                    f"{bound_content(thread.content, AUDIT_CHARS)}"}]
        r = await backend.chat(msgs, max_tokens=300, temperature=0.0)
        return parse_audit(r.get("text", ""))

    async def audit(self, thread, problem):
        async with self._sem:
            h = await self._verdict(self.harsh, thread, problem)
            l = await self._verdict(self.lenient, thread, problem)
            self.audits += 1
        d = audit_decision(h, l)
        return {"harsh": h, "lenient": l, "decision": d,
                "verdict": "drop" if d == "prune" else "rescue",
                "fix": (h.get("fix") or l.get("fix") or "")}
