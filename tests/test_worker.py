import asyncio
from synthmind.mindmap import MindMap
from synthmind.worker import run_phase


class FakeBackend:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    async def chat(self, messages, seed=0, temperature=0.7, max_tokens=512,
                   on_token=None, cancel=None):
        self.calls.append({"messages": messages, "max_tokens": max_tokens,
                           "seed": seed, "temperature": temperature})
        text = self.responses.pop(0)
        return {"text": text, "eval_count": len(text.split()), "cancelled": False}


def test_run_phase_extracts_tag_updates_content_and_tokens():
    mm = MindMap()
    tid = mm.add("engine vibration")
    t = mm.get(tid)
    be = FakeBackend(["Some reasoning.\nIDEA: balance shaft analogy"])
    r = asyncio.run(run_phase(t, be, "engine vibration"))
    assert r["phase"] == "SEED"
    assert r["tag"] == "balance shaft analogy"
    assert "balance shaft analogy" in t.content
    assert t.tokens_spent == r["tokens"] > 0
    assert be.calls[0]["max_tokens"] == 400  # SEED budget from M3


def test_run_phase_respects_phase_budget():
    mm = MindMap()
    t = mm.get(mm.add("x"))
    from synthmind.phases import advance
    advance(t, "WIREFRAME"); advance(t, "SIMULATE")
    be = FakeBackend(["VERDICT: viable\nREASON: holds"])
    asyncio.run(run_phase(t, be, "x"))
    assert be.calls[0]["max_tokens"] == 4000  # SIMULATE long budget
