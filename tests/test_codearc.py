from types import SimpleNamespace

from server.journey import lookup, relevant


def test_missing():
    assert "unavailable" in lookup(None, "Day 11")[1]
    assert "1–90" in lookup(None, "Day 91")[1]


def test_scope():
    assert relevant("CodeArc 2.0", "")
    assert relevant("How was it tested?", "codearc")
    assert not relevant("What about Qualcomm?", "codearc")
    assert not relevant("Show my skills", "")


def test_filters():
    calls = []

    def search(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(matches=[])

    store = SimpleNamespace(db=SimpleNamespace(documents=SimpleNamespace(search=search)))
    lookup(store, "What were the results?", "Day 90")
    lookup(store, "CodeArc overview")
    lookup(store, "The Raid")
    assert calls[0]["namespace"] == "codearc_2_0"
    assert calls[0]["filter"]["day_start"] == {"$lte": 90}
    assert len(calls[1]["filter"]["record"]["$in"]) == 4
    assert calls[2]["filter"]["phase"] == {"$eq": "The Raid"}
