"""A raw refusal count punishes good judgement; only overturned ones count."""
from synthmind.refusals import counts


def _t(verdict=None, decision="prune", audit=True):
    t = {"content": f"blah\nVERDICT: {verdict}\n" if verdict else "no tag",
         "meta": {}}
    if audit:
        t["meta"]["audit"] = {"decision": decision}
    return t


def test_a_refusal_the_auditor_confirmed_is_not_an_overturn():
    c = counts([_t("flawed", "prune")])
    assert c["audited"] == 1 and c["overturned"] == 0
    assert c["rate"] == 0.0


def test_only_auditor_overturns_count():
    c = counts([_t("flawed", "rescue"), _t("flawed", "prune")])
    assert c["audited"] == 2 and c["overturned"] == 1
    assert c["rate"] == 0.5


def test_the_denominator_is_the_prune_gate_not_the_final_verdict():
    """A rescued thread can finish as 'unsound' - it declined at the gate and
    was told the decline was wrong, so it belongs in BOTH the numerator and
    the audited denominator. Using the final verdict put it in 'unsound' and
    produced rates above 100%."""
    c = counts([_t("unsound", "rescue"), _t("flawed", "rescue"),
                _t("flawed", "prune")])
    assert c["audited"] == 3
    assert c["overturned"] == 2
    assert c["unsound"] == 1
    assert c["rate"] == round(2 / 3, 4)
    assert c["rate"] <= 1.0


def test_unsound_alone_never_reaches_the_gate():
    """M8 makes 'unsound' terminal, so an un-audited run has no overturns and
    no rate - not a fake zero."""
    c = counts([_t("unsound", audit=False)] * 10)
    assert c["audited"] == 0 and c["overturned"] == 0
    assert c["rate"] is None


def test_a_thread_that_never_declined_has_no_rate():
    c = counts([_t("viable", audit=False), _t(None, audit=False)])
    assert c["audited"] == 0
    assert c["rate"] is None
