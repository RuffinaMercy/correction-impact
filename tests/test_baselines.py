from corrimpact.baselines import truth_changed

A = [40, 30, 25, 20, 45]


def test_plus_8_on_second_purchase():
    assert truth_changed(A, {1: 8}, 3, 100, False) == {2}


def test_plus_3_on_second_purchase():
    assert truth_changed(A, {1: 3}, 3, 100, False) == set()   # your answer goes here