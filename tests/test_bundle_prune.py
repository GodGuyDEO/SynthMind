from synthmind.mindmap import MindMap


def test_bundle_creates_node_marks_members_keeps_access():
    mm = MindMap()
    a = mm.add("thread A claims X")
    b = mm.add("thread B claims not-X")
    bundle = mm.bundle(a, b, reason="X vs not-X")
    assert mm.get(a).status == "bundled"
    assert mm.get(b).status == "bundled"
    assert mm.get(a).seed == "thread A claims X"  # individually accessible
    bn = mm.get(bundle)
    assert bn.phase == "BUNDLE"
    assert bn.meta["reason"] == "X vs not-X"
    assert (a, bundle, "bundle") in set(mm.edges())
    assert (a, b, "conflict") in set(mm.edges())


def test_prune_records_reason_and_never_deletes():
    mm = MindMap()
    p = mm.add("primary")
    d = mm.add("weak daughter", parent=p)
    mm.prune(d, reason="no strong separation")
    assert mm.get(d).status == "pruned"
    assert mm.get(d).meta["prune_reason"] == "no strong separation"
    assert mm.get(p).status == "resident"


def test_bundle_rejects_self_and_unknown():
    mm = MindMap()
    a = mm.add("a")
    try:
        mm.bundle(a, a, reason="self")
        assert False
    except ValueError:
        pass
    try:
        mm.bundle(a, "m999", reason="ghost")
        assert False
    except KeyError:
        pass
