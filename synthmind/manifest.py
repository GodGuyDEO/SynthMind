"""Run provenance. Every results file carries the exact conditions that
produced it, because a number without its invocation is not reproducible -
and mis-invocations (a dropped flag, a stale checkout) otherwise surface hours
later as a plausible-looking result.
"""
import hashlib
import json
import os
import platform
import subprocess
import urllib.request


def _git_commit(root):
    try:
        r = subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() or None
    except Exception:
        return None


def _gpus():
    """Silicon identity matters more than hostname: 4x Pascal and 2x modified
    Turing are not interchangeable, and a chassis comparison is meaningless
    without knowing which cards produced the number."""
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total",
             "--format=csv,noheader"],
            capture_output=True, text=True, timeout=10)
        return [l.strip() for l in r.stdout.splitlines() if l.strip()]
    except Exception:
        return []


def _sha256(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def probe_backend(port, timeout=5):
    """Ask a serving backend what it is actually running.

    Model identity is the axis that moved 22 of 34 measured points, yet in
    llama.cpp mode the fleet is addressed by PORT only - a results file could
    say nothing about which weights produced it. llama-server reports the
    loaded GGUF through /v1/models; when that path is local we hash it so two
    files with the same name cannot be confused.
    """
    try:
        with urllib.request.urlopen(
                f"http://127.0.0.1:{port}/v1/models", timeout=timeout) as r:
            data = json.loads(r.read().decode())
    except Exception as e:
        return {"port": port, "error": f"{type(e).__name__}: {e}"}
    names = [m.get("name") or m.get("model") for m in data.get("models", [])]
    if not names:
        return {"port": port, "error": "server reported no model"}
    path = names[0]
    out = {"port": port, "name": os.path.basename(path) or path, "path": path}
    if os.path.exists(path):
        out["bytes"] = os.path.getsize(path)
        out["sha256"] = _sha256(path)
    return out


def build(argv, models, flags, root=None, backends=None):
    root = root or os.getcwd()
    return {
        "host": platform.node(),
        "gpus": _gpus(),
        "argv": list(argv),
        "git_commit": _git_commit(root),
        "models": models,
        "backends": backends or {},
        "flags": flags,
    }
