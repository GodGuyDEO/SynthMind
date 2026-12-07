"""M7 (a) — deterministic gate."""
from synthmind.gate import findings, verdict


def test_correct_constant_passes():
    assert findings("Using g = 9.81 m/s^2 for the fall calc.") == []


def test_wrong_constant_is_caught():
    f = findings("We take gravity g = 3.2 m/s^2.")
    assert len(f) == 1 and f[0]["check"] == "constant"
    assert f[0]["quantity"] == "gravity" and f[0]["stated"] == 3.2


def test_frequency_period_consistency_passes():
    assert findings("f = 50 Hz, so T = 0.02 s.") == []


def test_frequency_period_violation_is_caught():
    f = findings("The motor runs at f = 50 Hz with period T = 0.5 s.")
    assert any(x["check"] == "relation" for x in f)


def test_self_contradiction_is_caught():
    f = findings("The drone mass is 2 kg. Later we assume the drone mass is 200 kg.")
    assert any(x["check"] == "contradiction" for x in f)


def test_implausible_magnitude_is_caught():
    f = findings("A rotor diameter of 50 m sets the blade tip speed.")
    assert any(x["check"] == "magnitude" for x in f)


def test_verdict_ok_false_when_findings():
    v = verdict(["g = 9.81", "gravity g = 1.0"])
    assert v["ok"] is False and len(v["findings"]) == 1


def test_verdict_ok_true_when_clean():
    assert verdict(["g = 9.81 m/s^2", "f = 50 Hz, T = 0.02 s"])["ok"] is True


def test_gate_overrides_a_plausible_viable_verdict():
    import asyncio
    from types import SimpleNamespace
    from synthmind.mindmap import MindMap
    from synthmind.step import step_thread
    from synthmind.phases import advance
    from tests.test_worker import FakeBackend
    from synthmind.gate import verdict as gate_verdict

    mm = MindMap(); tid = mm.add("p")
    advance(mm.get(tid), "WIREFRAME"); advance(mm.get(tid), "SIMULATE")
    be = FakeBackend(["VERDICT: viable\nREASON: holds, using gravity g = 3.2 m/s^2"])
    gate = SimpleNamespace(verdict=lambda texts: gate_verdict(texts))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, gate=gate))
    t = mm.get(tid)
    assert t.phase == "WIREFRAME"          # forced to reframe, never resolved
    assert "GATE FINDING" in t.content
    assert t.meta["gate"]["ok"] is False


def test_gate_passes_a_clean_viable_verdict():
    import asyncio
    from types import SimpleNamespace
    from synthmind.mindmap import MindMap
    from synthmind.step import step_thread
    from synthmind.phases import advance
    from tests.test_worker import FakeBackend
    from synthmind.gate import verdict as gate_verdict

    mm = MindMap(); tid = mm.add("p")
    advance(mm.get(tid), "WIREFRAME"); advance(mm.get(tid), "SIMULATE")
    be = FakeBackend(["VERDICT: viable\nREASON: holds, g = 9.81 m/s^2"])
    gate = SimpleNamespace(verdict=lambda texts: gate_verdict(texts))
    asyncio.run(step_thread(mm, tid, be, "p", max_reframes=1, gate=gate))
    assert mm.get(tid).phase == "RESOLVE"


def test_simulate_prompt_requires_stated_quantities():
    from synthmind.prompts import PHASE_SYSTEM
    s = PHASE_SYSTEM["SIMULATE"]
    assert "value and unit" in s and "checked" in s


# --- unit-aware extraction: the first live run's false positives ---

def test_same_quantity_in_different_units_is_not_a_contradiction():
    txt = "rotor diameter 127 mm. Later: rotor diameter 0.15 m."
    assert [f for f in findings(txt) if f["check"] == "contradiction"] == []


def test_airspeed_density_next_to_thrust_is_not_captured():
    txt = "at sea level (rho = 1.225 kg/m^3) the thrust is 12.26 N"
    assert [f for f in findings(txt) if f["check"] == "contradiction"] == []


def test_grams_are_normalized_not_read_as_kg():
    assert findings("drone mass of 500 g, so 0.5 kg") == []


def test_real_magnitude_violation_still_caught_after_normalization():
    f = findings("drone mass 500 kg")
    assert any(x["check"] == "magnitude" and x["quantity"] == "drone mass" for x in f)


def test_unitless_number_is_not_evidence():
    assert findings("the thrust is 12.26") == []
