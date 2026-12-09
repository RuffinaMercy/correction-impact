from corrimpact.gap import gap_changed
from corrimpact.baselines import truth_changed

A = [40, 30, 25, 20, 45]


def test_gap_plus_8():
    assert gap_changed(A, {1: 8}, 3, 100) == ({2}, 1)


def test_gap_plus_3():
    assert gap_changed(A, {1: 3}, 3, 100) == (..., ...)     # your answer


def test_gap_plus_10_lands_on_the_line():
    assert gap_changed(A, {3: 10}, 3, 100) == (..., ...)    # your answer


def test_gap_plus_11_crosses_the_line():
    assert gap_changed(A, {3: 11}, 3, 100) == (..., ...)    # your answer


def test_gap_agrees_with_redo_everything():
    for corr in [{1: 8}, {1: 3}, {3: 10}, {3: 11}, {0: 60}, {2: -3}]:
        assert gap_changed(A, corr, 3, 100)[0] == truth_changed(A, corr, 3, 100, False)