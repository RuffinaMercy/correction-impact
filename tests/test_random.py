import random

from corrimpact.rule import simulate
from corrimpact.baselines import truth_changed, lineage_changed
from corrimpact.gap import gap_changed
from corrimpact.gap_chain import gap_chain_changed


def make_case(rng):
    """Make a random list of purchases, a random threshold, and random corrections."""
    n = rng.randint(3, 30)
    w = rng.randint(1, 6)
    a = [rng.randint(1, 20) for _ in range(n)]

    # put the threshold where some totals are close to it
    totals = simulate(a, w, 10**9, False)[0]
    theta = sorted(totals)[int(rng.choice([0.3, 0.6, 0.9]) * (n - 1))]

    corr = {}
    for j in rng.sample(range(n), rng.randint(1, min(3, n))):
        d = rng.choice([-1, 1]) * rng.randint(1, 15)
        d = max(d, -a[j])          # a purchase cannot go below zero
        if d != 0:
            corr[j] = d
    return a, w, theta, corr


def test_old_way_and_gap_way_agree_with_redo_everything():
    rng = random.Random(2027)
    for _ in range(2000):
        a, w, theta, corr = make_case(rng)
        if not corr:
            continue
        truth = truth_changed(a, corr, w, theta, False)
        lineage_set, lineage_count = lineage_changed(a, corr, w, theta)
        gap_set, gap_count = gap_changed(a, corr, w, theta)
        assert lineage_set == truth, (a, w, theta, corr)
        assert gap_set == truth, (a, w, theta, corr)
        assert gap_count <= lineage_count, (a, w, theta, corr)


def test_chain_way_agrees_with_redo_everything():
    rng = random.Random(2028)
    for _ in range(2000):
        a, w, theta, corr = make_case(rng)
        if not corr:
            continue
        truth = truth_changed(a, corr, w, theta, True)
        assert gap_chain_changed(a, corr, w, theta)[0] == truth, (a, w, theta, corr)

def test_no_wasted_rechecks():
    rng = random.Random(2029)
    for _ in range(3000):
        a, w, theta, corr = make_case(rng)
        if not corr:
            continue
        changed, rechecked = gap_changed(a, corr, w, theta)
        assert rechecked == len(changed), (a, w, theta, corr)
        changed, rechecked = gap_chain_changed(a, corr, w, theta)
        assert rechecked == len(changed), (a, w, theta, corr)