from corrimpact.baselines import truth_changed

A = [40, 30, 25, 20, 45]


def test_plus_8_on_second_purchase():
    assert truth_changed(A, {1: 8}, 3, 100, False) == {2}


def test_plus_3_on_second_purchase():
    assert truth_changed(A, {1: 3}, 3, 100, False) == set()   # your answer goes here

def test_plus_10_on_fourth_purchase_lands_exactly_on_the_line():
    assert truth_changed(A, {3: 10}, 3, 100, False) == set()


def test_plus_11_on_fourth_purchase_crosses_the_line():
    assert truth_changed(A, {3: 11}, 3, 100, False) == {4}