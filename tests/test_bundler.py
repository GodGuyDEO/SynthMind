import asyncio, json
from synthmind.mindmap import MindMap
from synthmind.bundler import ConflictBundler
from tests.test_worker import FakeBackend


def _resolved(mm, seed, concept):
    tid = mm.add(seed); t = mm.get(tid)
    t.phase = "RESOLVE"; t.status = "resolved"; t.content = f"CONCEPT: {concept}"
    return tid


def test_export_json_roundtrip():
    mm = MindMap(); a = mm.add("A"); b = mm.add("B", parent=a); mm.link(a, b, "analogy")
    d = mm.to_dict()
    assert len(d["threads"]) == 2
    assert {"src": a, "dst": b, "kind": "analogy"} in d["edges"]
    assert any(t["tid"] == a for t in d["threads"])


def test_bundler_bundles_conflicting_resolved():
    mm = MindMap()
    a = _resolved(mm, "A", "fix by adding mass")
    b = _resolved(mm, "B", "fix by removing mass")
    c = _resolved(mm, "C", "fix by damping")
    judge = FakeBackend(["CONFLICT: yes", "CONFLICT: no", "CONFLICT: no"])  # a-b yes, a-c no, b-c no
    bundler = ConflictBundler(judge)
    bids = asyncio.run(bundler.bundle_conflicts(mm, "vibration"))
    assert len(bids) == 1
    assert mm.get(a).status == "bundled" and mm.get(b).status == "bundled"
    assert mm.get(c).status == "resolved"   # non-conflicting untouched


def test_bundler_no_conflict_leaves_all_resolved():
    mm = MindMap()
    a = _resolved(mm, "A", "balance props"); b = _resolved(mm, "B", "damp mounts")
    judge = FakeBackend(["CONFLICT: no"])
    bids = asyncio.run(ConflictBundler(judge).bundle_conflicts(mm, "vibration"))
    assert bids == []
    assert mm.get(a).status == "resolved" and mm.get(b).status == "resolved"
