"""Thinking models must not read as empty."""
from scripts.completion import completion_text


def test_content_is_preferred():
    m = {"content": "VERDICT: flawed", "reasoning": "thinking..."}
    assert completion_text(m) == "VERDICT: flawed"


def test_reasoning_is_used_when_content_is_empty():
    m = {"content": "", "reasoning": "long think\nVERDICT: unsound"}
    assert "unsound" in completion_text(m)


def test_reasoning_is_used_when_content_is_missing():
    assert completion_text({"reasoning": "VERDICT: viable"}) == "VERDICT: viable"


def test_no_field_yields_empty_not_an_error():
    assert completion_text({}) == ""
