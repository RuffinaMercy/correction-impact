from corrimpact.rule import simulate

A = [40, 30, 25, 20, 45]


def test_old_sums_match_hand_calculation():
    S, flags, c = simulate(A, 3, 100, False)
    assert S == [40, 70, 95, 75, 90]
    assert flags == [False] * 5


def test_correction_flips_only_third_decision():
    S, flags, c = simulate([40, 38, 25, 20, 45], 3, 100, False)
    assert S == [40, 78, 103, 83, 90]
    assert flags == [False, False, True, False, False]


def test_blocked_transaction_stops_counting():
    S, flags, c = simulate([40, 38, 25, 20, 45], 3, 100, True)
    assert S == [40, 78, 103, 58, 65]
    assert flags == [False, False, True, False, False]