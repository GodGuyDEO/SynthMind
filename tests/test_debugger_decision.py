from synthmind.debugger import pool_decision


def test_consensus_flawed_prunes():
    assert pool_decision("flawed", "flawed") == "prune"


def test_disagreement_reframes():
    assert pool_decision("flawed", "ok") == "reframe"
    assert pool_decision("ok", "flawed") == "reframe"


def test_both_ok_stall_reframes():
    assert pool_decision("ok", "ok") == "reframe"
