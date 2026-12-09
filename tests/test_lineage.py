from corrimpact.baselines import lineage_changed

A = [40, 30, 25, 20, 45]


def test_lineage_plus_8():
    assert lineage_changed(A, {1: 8}, 3, 100) == ({2}, 3)


def test_lineage_plus_3():
    assert lineage_changed(A, {1: 3}, 3, 100) == (set(), 3)


def test_lineage_plus_11_on_fourth_purchase():
    assert lineage_changed(A, {3: 11}, 3, 100) == ({4}, 2)