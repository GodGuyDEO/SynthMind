import asyncio
from synthmind.mindmap import MindMap
from synthmind.bundler import ConflictBundler, CONCEPT_MAX_CHARS
from tests.test_worker import FakeBackend


def test_conflict_prompt_is_bounded():
    class FakeThread:
        def __init__(self, c): self.content = c
    long_a = "A" * 9000
    long_b = "B" * 9000
    captured = {}
    class Capture(FakeBackend):
        async def chat(self, msgs, **kw):
            captured["user"] = msgs[1]["content"]
            return {"text": "CONFLICT: no", "eval_count": 1}
    asyncio.run(ConflictBundler(Capture([])).conflicts(FakeThread(long_a), FakeThread(long_b), "p"))
    # both concepts truncated to CONCEPT_MAX_CHARS, prompt stays well under 4096 tok
    assert ("A" * CONCEPT_MAX_CHARS) in captured["user"]
    assert ("A" * (CONCEPT_MAX_CHARS + 1)) not in captured["user"]
    assert len(captured["user"]) < 2 * CONCEPT_MAX_CHARS + 200
