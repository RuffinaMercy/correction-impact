from corrimpact.gap_chain import gap_chain_changed
from corrimpact.baselines import truth_changed

A = [70, 40, 20, 35, 10]


def test_chain_example():
    assert gap_chain_changed(A, {1: -15}, 3, 100) == ({1, 2}, 2)


def test_tiny_correction_is_skipped():
    assert gap_chain_changed(A, {1: -5}, 3, 100) == (set(), 0)


def test_minus_9_is_skipped():
    assert gap_chain_changed(A, {1: -9}, 3, 100) == (set(), 0)


def test_minus_10_starts_a_chain():
    assert gap_chain_changed(A, {1: -10}, 3, 100) == ({1, 2}, 2)

def test_agrees_with_redo_everything():
    for corr in [{1: -15}, {1: -10}, {1: -9}, {1: -5}, {0: -30}, {2: 5}, {3: 80}]:
        assert gap_chain_changed(A, corr, 3, 100)[0] == truth_changed(A, corr, 3, 100, True)