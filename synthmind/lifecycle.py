"""Deterministic lifecycle driver (OUTLINE §3): strings phases together.
SEED -> WIREFRAME -> SIMULATE -> RESOLVE (viable) | PRUNE (flawed) |
debugger reframe SIMULATE->WIREFRAME on uncertain/stall (M3/M4 lesson:
stall EVIDENCE triggers reframe, not mere promise). Transitions are code;
phase content is the model's decision."""
import re
from .phases import advance
from .worker import run_phase


def parse_verdict(tag):
    if not tag:
        return "uncertain"
    first = tag.split()[0].lower()
    return re.sub(r"[^a-z]", "", first) or "uncertain"


async def run_lifecycle(mm, tid, backend, problem, max_reframes=1,
                        seed=0, temperature=0.7, auditor=None):
    t = mm.get(tid)
    trace = []

    async def step():
        be = backend.for_phase(t.phase) if hasattr(backend, "for_phase") else backend
        r = await run_phase(t, be, problem, seed=seed,
                            temperature=temperature)
        trace.append(r)
        return r

    await step()                       # SEED
    advance(t, "WIREFRAME")
    await step()                       # WIREFRAME
    advance(t, "SIMULATE")
    reframes = 0
    while True:
        r = await step()               # SIMULATE
        verdict = parse_verdict(r["tag"])
        if verdict == "viable":
            advance(t, "RESOLVE")
            await step()               # RESOLVE
            t.status = "resolved"
            break
        if verdict == "unsound":
            # The brief cannot be satisfied. That is a terminal ANSWER, not
            # a stall: reworking cannot rescue an impossible premise, and
            # pruning it discards the one correct thing the thread produced.
            t.meta["verdict"] = "unsound"
            t.status = "rejected"
            break
        # M5: flawed OR uncertain -> fine-tune -> higher-res re-sim -> test against knowledge
        t.stall_count += 1
        if reframes < max_reframes:
            reframes += 1
            advance(t, "WIREFRAME")    # meta-debugger reframe
            await step()
            advance(t, "SIMULATE")
            continue
        # M6: prune-bound -> one appeal from the fast auditor
        from .step import _audit_appeal
        if await _audit_appeal(t, problem, auditor):
            advance(t, "WIREFRAME")
            await step()
            advance(t, "SIMULATE")
            continue
        advance(t, "PRUNE")
        mm.prune(tid, reason=("auditor confirms flaw" if t.meta.get("audit")
                              else "stalled, uncertain after reframe"))
        break
    return {"tid": tid, "final_phase": t.phase, "status": t.status,
            "reframes": reframes, "stall_count": t.stall_count,
            "tokens": t.tokens_spent, "trace": trace}
