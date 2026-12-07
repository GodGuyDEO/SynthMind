from synthmind.mindmap import MindMap, EDGE_KINDS


def test_add_returns_unique_ids_and_get_roundtrips():
    mm = MindMap()
    a = mm.add("lawnmower engine analogy")
    b = mm.add("car engine comparison")
    assert a != b
    assert mm.get(a).seed == "lawnmower engine analogy"
    assert mm.get(a).phase == "SEED"
    assert mm.get(a).status == "resident"


def test_parent_child_creates_typed_edges():
    mm = MindMap()
    p = mm.add("primary thread")
    c = mm.add("daughter idea", parent=p)
    assert mm.get(c).parent == p
    kinds = {(s, d, k) for s, d, k in mm.edges(c)}
    assert (c, p, "daughter") in kinds
    assert (p, c, "parent") in {(s, d, k) for s, d, k in mm.edges(p)}


def test_link_rejects_unknown_kind_and_unknown_thread():
    mm = MindMap()
    a = mm.add("a")
    b = mm.add("b")
    try:
        mm.link(a, b, "telepathy")
        assert False, "unknown edge kind accepted"
    except ValueError:
        pass
    try:
        mm.link(a, "m999", "analogy")
        assert False, "unknown thread accepted"
    except KeyError:
        pass
    mm.link(a, b, "analogy")
    assert (a, b, "analogy") in set(mm.edges())


def test_edge_kinds_cover_profile_semantics():
    assert {"analogy", "conflict", "bundle", "parent", "daughter",
            "sim_result"} <= EDGE_KINDS
