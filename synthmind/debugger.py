"""Bias-paired meta-debugger (OUTLINE §5, M3). The profile's debugger thread:
activates on STALL EVIDENCE (repeated failures / trapped complexity), not mere
promise (M4 lesson). No single calibrated checker exists (probe battery):
Granite/9B lenient (verdict 0/3, miss flaws) but never false-alarm (no-FP 3/3);
Qwen3.5-4B harsh (verdict 3/3, catches flaws) but hallucinates errors (no-FP
0/3). The pool spans the bias space. DECISION RULE derived from that evidence:
prune only on CONSENSUS flaw (agreement-dominated, fact #88); disagreement or
both-ok stall triggers an informed reframe. E3 live finding: bias roles are
prompt-dependent, so single-arm verdicts are not trustworthy.
Generates an INFORMED reframe (alternative logic process), not a blind re-run."""
import re
from .prompts import extract_tag

STALL_THRESHOLD = 2

# Same slot budget as the auditor: the debugger runs on 2048-token backends.
DEBUG_CHARS = 2400

REVIEW_SYSTEM = ("You are a proofreader. Review the reasoning thread for genuine "
                 "flaws. The VERY LAST line must be exactly: VERDICT: ok|flawed")
DEBUGGER_SYSTEM = ("You are the meta-debugger. A reasoning thread is STUCK "
                   "(repeated failures or trapped complexity). Diagnose what is "
                   "wrong with its framing ('you're looking at this wrong') and "
                   "propose ONE specific alternative logic process to test. "
                   "The VERY LAST line must be exactly: REFRAME: <one line>")


def detect_stall(thread, threshold=STALL_THRESHOLD):
    return thread.stall_count >= threshold


def pool_decision(harsh_verdict, lenient_verdict):
    # Agreement-dominated (probe battery fact #88). E3 live finding: harsh/lenient
    # bias roles are PROMPT-DEPENDENT (4B/Granite inverted vs the battery on this
    # review prompt), so a single arm's 'flawed' is not trustworthy. Prune only on
    # CONSENSUS flaw; disagreement or both-ok stall -> informed reframe (recoverable).
    if harsh_verdict == "flawed" and lenient_verdict == "flawed":
        return "prune"
    return "reframe"


class DebuggerPool:
    def __init__(self, harsh, lenient):
        self.harsh = harsh
        self.lenient = lenient

    async def _verdict(self, backend, thread, problem):
        msgs = [{"role": "system", "content": REVIEW_SYSTEM},
                {"role": "user", "content": f"PROBLEM: {problem}\nTHREAD:\n{thread.content[-DEBUG_CHARS:]}\nReview for genuine flaws."}]
        r = await backend.chat(msgs, max_tokens=200, temperature=0.0)
        v = (extract_tag(r["text"], "VERDICT") or "ok").split()[0].lower()
        v = re.sub(r"[^a-z]", "", v)
        return v if v in ("ok", "flawed") else "ok"

    async def review(self, thread, problem):
        h = await self._verdict(self.harsh, thread, problem)
        l = await self._verdict(self.lenient, thread, problem)
        return {"harsh": h, "lenient": l, "decision": pool_decision(h, l)}

    async def reframe(self, thread, problem):
        msgs = [{"role": "system", "content": DEBUGGER_SYSTEM},
                {"role": "user", "content": f"PROBLEM: {problem}\nSTUCK THREAD:\n{thread.content[-DEBUG_CHARS:]}\nPropose an alternative logic process."}]
        r = await self.harsh.chat(msgs, max_tokens=400, temperature=0.7)
        return extract_tag(r["text"], "REFRAME") or ""
