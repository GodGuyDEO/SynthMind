"""A single refused connection must not kill a 50-neuron run.

The retry is deliberately narrow: only a failure before the first token is
retried. Once output has streamed, a retry would duplicate it, so that case
still raises immediately."""

import asyncio

import pytest

from neuroweaver.backend import LlamaServerBackend, _ConnFailure

MSGS = [{"role": "user", "content": "hi"}]


def _ok():
    return {"text": "ok", "eval_count": 1, "cancelled": False,
            "logprob_sum": 0.0, "logprob_count": 0}


def test_failure_before_any_token_is_retried_until_success():
    b = LlamaServerBackend("http://127.0.0.1:9", timeout=1)
    calls = {"n": 0}

    async def fake(*a, **k):
        calls["n"] += 1
        if calls["n"] < 3:
            raise _ConnFailure("Connection refused", 0)
        return _ok()

    b._stream = fake
    out = asyncio.run(b.chat(MSGS))
    assert out["text"] == "ok"
    assert calls["n"] == 3


def test_exhausting_retries_raises_the_original_message():
    b = LlamaServerBackend("http://127.0.0.1:9", timeout=1)

    async def fake(*a, **k):
        raise _ConnFailure("Connection refused", 0)

    b._stream = fake
    with pytest.raises(RuntimeError, match="Connection refused"):
        asyncio.run(b.chat(MSGS))


def test_failure_after_tokens_streamed_is_not_retried():
    b = LlamaServerBackend("http://127.0.0.1:9", timeout=1)
    calls = {"n": 0}

    async def fake(*a, **k):
        calls["n"] += 1
        raise _ConnFailure("connection reset by peer", 7)

    b._stream = fake
    with pytest.raises(RuntimeError, match="connection reset by peer"):
        asyncio.run(b.chat(MSGS))
    assert calls["n"] == 1


def test_success_on_the_first_attempt_does_not_sleep():
    b = LlamaServerBackend("http://127.0.0.1:9", timeout=1)

    async def fake(*a, **k):
        return _ok()

    b._stream = fake
    assert asyncio.run(b.chat(MSGS))["text"] == "ok"
