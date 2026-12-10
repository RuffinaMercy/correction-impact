from corrimpact.baselines import truth_changed

A = [70, 40, 20, 35, 10]


def test_chain_with_cancelling():
    assert truth_changed(A, {1: -15}, 3, 100, True) == {1, 2}


def test_same_correction_without_cancelling():
    assert truth_changed(A, {1: -15}, 3, 100, False) == {1}