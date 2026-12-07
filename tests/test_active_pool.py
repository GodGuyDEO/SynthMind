from synthmind.fleet_scheduler import ActivePool


def test_role_mapping():
    p = ActivePool({"ideation": 8, "simulation": 4})
    assert p.role("SEED") == "ideation"
    assert p.role("WIREFRAME") == "ideation"
    assert p.role("SIMULATE") == "simulation"
    assert p.role("RESOLVE") == "simulation"


def test_acquire_bounded_by_capacity():
    p = ActivePool({"ideation": 2, "simulation": 1})
    assert p.try_acquire("SEED")
    assert p.try_acquire("WIREFRAME")
    assert not p.try_acquire("SEED")      # ideation full
    assert p.try_acquire("SIMULATE")      # simulation has 1
    assert not p.try_acquire("RESOLVE")   # simulation full


def test_release_frees_slot():
    p = ActivePool({"ideation": 1, "simulation": 1})
    assert p.try_acquire("SEED")
    assert not p.try_acquire("SEED")
    p.release_role("ideation")
    assert p.try_acquire("SEED")


def test_used_counts():
    p = ActivePool({"ideation": 8, "simulation": 4})
    p.try_acquire("SEED"); p.try_acquire("SIMULATE")
    assert p.used == {"ideation": 1, "simulation": 1}
    assert p.active_count() == 2
