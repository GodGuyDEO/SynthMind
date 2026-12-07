"""Single-phase step + deterministic transition (M2c). The unit the
concurrent scheduler runs per promoted thread. Extracted from the
single-thread lifecycle so phases can interleave across threads."""
from .phases import advance
from .worker import run_phase
from .lifecycle import parse_verdict
from .debugger import detect_stall


async def step_thread(mm, tid, backend, problem, max_reframes=1,
                      seed=0, temperature=0.7, debugger=None, auditor=None,
                      tick=0, incubate=0, gate=None):
    t = mm.get(tid)
    # Terminal threads are never promoted by the scheduler. Be a no-op if
    # called anyway rather than crashing on a phase with no prompt (PRUNE).
    if t.status in ("pruned", "rejected", "resolved"):
        return {"phase": t.phase, "tag": None, "status": t.status, "tokens": 0}
    problem = t.problem or problem      # a battery thread carries its own question
    phase = t.phase
    be = backend.for_phase(phase) if hasattr(backend, "for_phase") else backend
    r = await run_phase(t, be, problem, seed=seed, temperature=temperature)
    if phase == "SEED":
        advance(t, "WIREFRAME")
    elif phase == "WIREFRAME":
        advance(t, "SIMULATE")
    elif phase == "SIMULATE":
        v = parse_verdict(r["tag"])
        if v == "viable" and gate is not None:
            # M7 (a): a deterministically false claim overrides a plausible-sounding
            # 'viable'. This is code checking the work, not another model's opinion.
            gv = gate.verdict([t.content])
            if not gv["ok"]:
                t.meta["gate"] = gv
                t.content = (t.content + "\nGATE FINDING: "
                             + _gate_summary(gv)).strip()
                v = "flawed"
        if v == "viable":
            advance(t, "RESOLVE")
        elif v == "unsound":
            # M8: the brief cannot be satisfied. Terminal answer, not a
            # stall - the fleet path must honour it too, or every battery
            # thread that correctly rejects an impossible brief is pruned.
            t.meta["verdict"] = "unsound"
            t.status = "rejected"
        else:
            # M5: flawed OR uncertain -> fine-tune -> higher-res re-sim -> knowledge/experience test
            t.stall_count += 1
            reframes = t.meta.get("reframes", 0)
            prune = False
            prune_reason = "stalled, uncertain after reframe"
            if debugger is not None and detect_stall(t):
                review = await debugger.review(t, problem)
                if review["decision"] == "prune":
                    prune = True
                    prune_reason = "debugger: lenient arm confirms flaw"
                elif reframes < max_reframes:
                    t.meta["reframes"] = reframes + 1
                    rf = await debugger.reframe(t, problem)
                    t.meta["reframe"] = rf
                    t.content = (t.content + "\nDEBUGGER REFRAME: " + rf).strip()
                    advance(t, "WIREFRAME")
                else:
                    prune = True
                    prune_reason = "stalled after debugger reframe"
            elif reframes < max_reframes:
                t.meta["reframes"] = reframes + 1
                advance(t, "WIREFRAME")
            else:
                prune = True
            if prune:
                # M6: one appeal from a faster/differently-biased auditor
                if await _audit_appeal(t, problem, auditor):
                    return r
                # M7: incubate instead of killing a hard thread outright
                if incubate and t.meta.get("suspensions", 0) < 1:
                    t.meta["suspensions"] = t.meta.get("suspensions", 0) + 1
                    t.meta["suspend_until"] = tick + incubate
                    t.status = "suspended"
                    advance(t, "SUSPEND")
                    return r
                if t.meta.get("audit"):
                    prune_reason = "auditor confirms flaw"
                advance(t, "PRUNE")
                mm.prune(tid, reason=prune_reason)
    elif phase == "RESOLVE":
        t.status = "resolved"
    return r


def _gate_summary(gv):
    """One line describing the first deterministic violation, for the trace."""
    f = gv["findings"][0]
    return (f"{f['check']}: {f['quantity']} stated {f.get('stated')} "
            f"(expected {f.get('expected', f.get('envelope'))})")


async def _audit_appeal(t, problem, auditor):
    """M6 prune gate. ONE appeal per thread.

    A rescue returns the thread to SIMULATE with `reframes` already exhausted,
    so without this guard the very next flawed verdict re-enters the gate and
    gets rescued again - unbounded. Measured: threads at 17 stalls / 37 steps
    and 2x the token spend in the first audited battery.
    """
    if auditor is None:
        return False
    if t.meta.get("audit_rescued"):
        return False
    try:
        a = await auditor.audit(t, problem)
    except Exception as e:                      # a failed appeal must not kill the run
        t.meta["audit"] = {"decision": "error", "error": f"{type(e).__name__}: {e}"}
        return False
    t.meta["audit"] = a
    if a.get("decision") == "rescue":
        t.meta["audit_rescued"] = True
        remedy = a.get("fix") or "auditor: flaw not confirmed"
        t.meta["reframe"] = remedy
        t.content = (t.content + "\nAUDITOR APPEAL: " + remedy).strip()
        advance(t, "WIREFRAME")
        return True
    return False
