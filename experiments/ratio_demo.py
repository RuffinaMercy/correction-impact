import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from corrimpact.rule import simulate
from corrimpact.baselines import truth_changed, lineage_changed
from corrimpact.gap import gap_changed


def run(n, w, max_correction, how_many, quantile, seed=1):
    rng = random.Random(seed)
    a = [rng.randint(1, 20) for _ in range(n)]
    totals = simulate(a, w, 10**9, False)[0]
    theta = sorted(totals)[int(quantile * (n - 1))]

    corr = {}
    for j in rng.sample(range(n), how_many):
        d = rng.choice([-1, 1]) * rng.randint(1, max_correction)
        corr[j] = max(d, -a[j])

    truth = truth_changed(a, corr, w, theta, False)
    old_set, old_count = lineage_changed(a, corr, w, theta)
    gap_set, gap_count = gap_changed(a, corr, w, theta)
    assert old_set == truth and gap_set == truth     # both must still be exactly right
    return len(truth), old_count, gap_count


if __name__ == "__main__":
    print("bag size w | really changed | old way rechecks | gap way rechecks | ratio")
    for w in (5, 20, 50):
        changed, old, gap = run(n=10000, w=w, max_correction=5, how_many=50, quantile=0.9)
        print(f"{w:10d} | {changed:14d} | {old:16d} | {gap:16d} | {old / max(gap, 1):5.1f}")