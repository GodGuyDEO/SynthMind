"""A thinking model served through ollama puts its reasoning in a separate
delta field. Reading only `content` made every such model look like a
runaway: empty text, no VERDICT, threads stalled."""

import asyncio
import json

from neuroweaver.backend import LlamaServerBackend


class _FakeResp:
    """Minimal file-like SSE response."""

    def __init__(self, lines):
        self._lines = lines

    def __iter__(self):
        return iter(self._lines)

    def close(self):
        pass


def _sse(payload):
    return f"data: {json.dumps(payload)}\n\n".encode()


def _install_fake(monkeypatch, chunks):
    lines = [_sse(c) for c in chunks] + [b"data: [DONE]\n\n"]
    monkeypatch.setattr(
        "urllib.request.urlopen",
        lambda req, timeout=None: _FakeResp(lines))


def test_reasoning_delta_is_captured(monkeypatch):
    _install_fake(monkeypatch, [
        {"choices": [{"delta": {"role": "assistant", "reasoning": "thinking..."}}]},
        {"choices": [{"delta": {"content": "VERDICT: flawed"}}]},
        {"choices": [{"delta": {}}],
         "usage": {"completion_tokens": 9}},
    ])
    b = LlamaServerBackend("http://127.0.0.1:9", timeout=1)
    out = asyncio.run(b.chat([{"role": "user", "content": "hi"}]))
    assert "thinking..." in out["text"]
    assert "VERDICT: flawed" in out["text"]


def test_content_only_response_still_works(monkeypatch):
    _install_fake(monkeypatch, [
        {"choices": [{"delta": {"content": "answer"}}]},
        {"choices": [{"delta": {}}], "usage": {"completion_tokens": 1}},
    ])
    b = LlamaServerBackend("http://127.0.0.1:9", timeout=1)
    out = asyncio.run(b.chat([{"role": "user", "content": "hi"}]))
    assert out["text"] == "answer"


def test_empty_reasoning_delta_does_not_mask_content(monkeypatch):
    # a chunk carrying an empty reasoning string must fall through to content
    _install_fake(monkeypatch, [
        {"choices": [{"delta": {"reasoning": "", "content": "real"}}]},
        {"choices": [{"delta": {}}], "usage": {"completion_tokens": 1}},
    ])
    b = LlamaServerBackend("http://127.0.0.1:9", timeout=1)
    out = asyncio.run(b.chat([{"role": "user", "content": "hi"}]))
    assert out["text"] == "real"
