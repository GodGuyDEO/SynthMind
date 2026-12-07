"""Battery run: per-thread questions + the scoreboard that groups them."""
import json
import os
from synthmind.mindmap import MindMap
from scripts.scoreboard import scoreboard

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_thread_carries_its_own_problem():
    mm = MindMap()
    tid = mm.add("a question", problem="a question")
    assert mm.get(tid).problem == "a question"


def test_problem_round_robin_covers_every_question():
    battery = json.load(open(os.path.join(ROOT, "problems/battery.json")))
    mm = MindMap()
    n = len(battery) * 3
    for i in range(n):
        p = battery[i % len(battery)]
        tid = mm.add(p["problem"], problem=p["problem"])
        mm.get(tid).meta["problem_id"] = p["id"]
    ids = [mm.get(tid).meta["problem_id"] for tid in mm._threads]
    assert set(ids) == {p["id"] for p in battery}
    assert len(ids) == n


def test_export_includes_problem():
    mm = MindMap()
    mm.add("q", problem="q")
    assert mm.to_dict()["threads"][0]["problem"] == "q"


def test_scoreboard_groups_by_question(tmp_path):
    d = {"threads": [
        {"tid": "m1", "status": "resolved", "tokens": 10, "problem": "a",
         "meta": {"problem_id": "a", "gate": {"ok": False}, "audit": {"x": 1}}},
        {"tid": "m2", "status": "pruned", "tokens": 20, "problem": "a",
         "meta": {"problem_id": "a"}},
        {"tid": "m3", "status": "resolved", "tokens": 30, "problem": "b",
         "meta": {"problem_id": "b"}},
    ]}
    p = tmp_path / "b.json"
    p.write_text(json.dumps(d))
    sb = scoreboard(str(p))
    assert sb["a"] == {"n": 2, "resolved": 1, "pruned": 1, "tok": 30,
                       "gate": 1, "audit": 1}
    assert sb["b"]["resolved"] == 1 and sb["b"]["gate"] == 0
