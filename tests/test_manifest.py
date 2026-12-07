"""A result without its invocation is not reproducible."""
import hashlib
import json

from synthmind.manifest import build, probe_backend
from synthmind.mindmap import MindMap


def test_manifest_carries_the_invocation_and_the_silicon():
    m = build(["legion", "50", "--audit"], {"ideation": "granite"},
              {"audit": True}, root=".")
    assert m["argv"] == ["legion", "50", "--audit"]
    assert m["models"] == {"ideation": "granite"}
    assert m["flags"] == {"audit": True}
    assert m["host"]                       # identifies the chassis
    assert isinstance(m["gpus"], list)     # silicon identity, not hostname


def test_git_commit_is_recorded_when_inside_a_repo():
    m = build([], {}, {}, root=".")
    assert m["git_commit"] is None or len(m["git_commit"]) >= 7


def _fake_response(payload):
    class R:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return json.dumps(payload).encode()
    return R()


def test_probe_backend_reports_the_served_model(monkeypatch, tmp_path):
    gguf = tmp_path / "granite-4.0-h-tiny-Q4_K_M.gguf"
    gguf.write_bytes(b"weights")
    monkeypatch.setattr("urllib.request.urlopen",
                        lambda url, timeout=5: _fake_response(
                            {"models": [{"name": str(gguf)}]}))
    info = probe_backend(8080)
    assert info["port"] == 8080
    assert info["name"] == "granite-4.0-h-tiny-Q4_K_M.gguf"
    assert info["bytes"] == 7
    assert info["sha256"] == hashlib.sha256(b"weights").hexdigest()


def test_probe_backend_records_failure_instead_of_raising(monkeypatch):
    def boom(url, timeout=5):
        raise OSError("connection refused")
    monkeypatch.setattr("urllib.request.urlopen", boom)
    info = probe_backend(9999)
    assert "error" in info and "refused" in info["error"]
    assert "name" not in info


def test_build_embeds_backend_identity():
    m = build(["legion", "50"], {"ideation": None}, {}, root=".",
              backends={"ideation": {"name": "granite.gguf", "sha256": "abc"}})
    assert m["backends"]["ideation"]["sha256"] == "abc"


def test_a_results_export_embeds_the_manifest():
    mm = MindMap()
    mm.manifest = build(["legion", "50"], {}, {})
    d = mm.to_dict()
    assert d["manifest"]["argv"] == ["legion", "50"]
    assert "threads" in d                   # old readers keep working
