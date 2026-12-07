"""M6 — bias-paired verdict auditor at the prune gate."""
import asyncio
from synthmind.mindmap import MindMap
from synthmind.auditor import AuditPool, parse_audit, audit_decision
from synthmind.step import step_thread
from synthmind.phases import advance
from tests.test_worker import FakeBackend


def test_parse_audit_keep():
    assert parse_audit("reasoning...\nVERDICT: keep\nREASON: holds")["verdict"] == "keep"


def test_parse_audit_fix_carries_remedy():
    a = parse_audit("VERDICT: fix\nFIX: add damping")
    assert a["verdict"] == "fix"
    assert "damping" in a["fix"]


def test_parse_audit_garbage_is_uncertain():
    assert parse_audit("no tags at all")["verdict"] == "uncertain"


def test_legacy_auditor_words_still_parse():
    """Models keep emitting the old vocabulary after a prompt rename. This
    parser only sees AUDITOR_SYSTEM responses, never worker output, so the
    legacy words are unambiguous here. Mapping them to 'uncertain' instead
    silently turned every audit into a rescue."""
    assert parse_audit("VERDICT: unsound\nREASON: bad")["verdict"] == "drop"
    assert parse_audit("VERDICT: sound\nREASON: ok")["verdict"] == "keep"


def test_decision_prunes_only_when_both_arms_drop():
    assert audit_decision({"verdict": "drop"}, {"verdict": "drop"}) == "prune"
    assert audit_decision({"verdict": "drop"}, {"verdict": "keep"}) == "rescue"
    assert audit_decision({"verdict": "keep"}, {"verdict": "drop"}) == "rescue"
    assert audit_decision({"verdict": "keep"}, {"verdict": "keep"}) == "rescue"


def _auditor(harsh_reply, lenient_reply):
    return AuditPool(FakeBackend([harsh_reply]), FakeBackend([lenient_reply]))


def test_audit_runs_both_arms_and_returns_decision():
    ap = _auditor("VERDICT: drop\nREASON: no", "VERDICT: keep\nREASON: ok")
    mm = MindMap(); tid = mm.add("p")
    out = asyncio.run(ap.audit(mm.get(tid), "p"))
    assert out["decision"] == "rescue"
    assert ap.audits == 1
    assert len(ap.harsh.calls) == 1 and len(ap.lenient.calls) == 1


def _prune_bound(replies):
    mm = MindMap(); tid = mm.add("p")
    advance(mm.get(tid), "WIREFRAME"); advance(mm.get(tid), "SIMULATE")
    be = FakeBackend(replies)
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # flawed -> WIREFRAME
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))  # WIREFRAME -> SIMULATE
    return mm, tid, be


def test_prune_gate_rescues_on_bias_disagreement():
    mm, tid, be = _prune_bound(
        ["VERDICT: flawed\nREASON: a", "MODEL: x", "VERDICT: flawed\nREASON: b"])
    aud = _auditor("VERDICT: drop\nREASON: no", "VERDICT: keep\nREASON: salvageable")
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, auditor=aud))
    t = mm.get(tid)
    assert t.status != "pruned"
    assert t.phase == "WIREFRAME"
    assert t.meta["audit"]["decision"] == "rescue"


def test_prune_gate_confirms_when_both_arms_unsound():
    mm, tid, be = _prune_bound(
        ["VERDICT: flawed\nREASON: a", "MODEL: x", "VERDICT: flawed\nREASON: b"])
    aud = _auditor("VERDICT: drop\nREASON: no", "VERDICT: drop\nREASON: agreed")
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, auditor=aud))
    assert mm.get(tid).status == "pruned"


def test_rescue_is_one_shot_not_an_infinite_loop():
    """The audit gate says 'one appeal'. Without a bound, a rescued thread
    re-enters SIMULATE with reframes still exhausted, fails again, and is
    rescued again - forever. The audit run showed threads at 17 stalls and
    37 history steps, burning 2x the tokens of the no-audit run."""
    class AlwaysRescue:
        def __init__(self):
            self.calls = 0

        async def audit(self, t, problem):
            self.calls += 1
            return {"decision": "rescue", "verdict": "keep",
                    "fix": "try once more", "reason": "flaw not confirmed"}

    replies = ["VERDICT: flawed\nREASON: a", "MODEL: x"] + \
              ["VERDICT: flawed\nREASON: again"] * 30
    mm, tid, be = _prune_bound(replies)
    aud = AlwaysRescue()
    for _ in range(12):
        asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1,
                                auditor=aud))
    t = mm.get(tid)
    assert t.status == "pruned"
    assert aud.calls == 1                 # not 12
    assert len(be.calls) < 12             # stopped consuming budget


def test_rescue_fix_enters_the_trace():
    mm, tid, be = _prune_bound(
        ["VERDICT: flawed\nREASON: a", "MODEL: x", "VERDICT: flawed\nREASON: b"])
    aud = _auditor("VERDICT: drop\nFIX: model the damping term",
                   "VERDICT: keep\nREASON: ok")
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, auditor=aud))
    assert "damping term" in mm.get(tid).content


def test_a_failed_audit_does_not_kill_the_thread():
    # a backend that blows up (over-long prompt, dead server) must fail safe:
    # the prune stands, the run continues.
    import asyncio
    from synthmind.mindmap import MindMap
    from synthmind.step import step_thread
    from synthmind.phases import advance
    from tests.test_worker import FakeBackend

    class Boom:
        async def chat(self, *a, **k):
            raise RuntimeError("HTTP 400: Bad Request")

    mm = MindMap(); tid = mm.add("p")
    advance(mm.get(tid), "WIREFRAME"); advance(mm.get(tid), "SIMULATE")
    be = FakeBackend(["VERDICT: flawed\nREASON: a", "MODEL: x",
                      "VERDICT: flawed\nREASON: b"])
    aud = AuditPool(Boom(), Boom())
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, auditor=aud))
    t = mm.get(tid)
    assert t.status == "pruned"
    assert t.meta["audit"]["decision"] == "error"
