from corrimpact.baselines import truth_changed
from corrimpact.gap import gap_changed
from corrimpact.gap_chain import gap_chain_changed

SHORT = [50, 120, 90]            # bag of 1: each total is just the purchase itself
A = [40, 30, 25, 20, 45]


def test_bag_of_one_big_correction():
    assert truth_changed(SHORT, {0: 60}, 1, 100, False) == {0}


def test_bag_of_one_lands_on_the_line_from_above():
    assert truth_changed(SHORT, {1: -20}, 1, 100, False) == {1}


def test_bag_of_one_lands_on_the_line_from_below():
    assert truth_changed(SHORT, {2: 10}, 1, 100, False) == set()


def test_last_purchase_only_affects_itself():
    assert truth_changed(A, {4: 60}, 3, 100, False) == {4}


def test_first_purchase_pushes_three_people_over():
    assert truth_changed(A, {0: 61}, 3, 100, False) == {0, 1, 2}


def test_first_purchase_lands_exactly_on_the_line():
    assert truth_changed(A, {0: 60}, 3, 100, False) == {1, 2}


def test_gap_methods_agree_on_all_edges():
    cases = [(SHORT, {0: 60}, 1), (SHORT, {1: -20}, 1), (SHORT, {2: 10}, 1),
             (A, {4: 60}, 3), (A, {0: 61}, 3), (A, {0: 60}, 3)]
    for a, corr, w in cases:
        assert gap_changed(a, corr, w, 100)[0] == truth_changed(a, corr, w, 100, False)
        assert gap_chain_changed(a, corr, w, 100)[0] == truth_changed(a, corr, w, 100, True)