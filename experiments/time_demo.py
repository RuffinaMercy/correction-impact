import os
import random
import sys
import time

import duckdb

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from corrimpact.rule import simulate
from corrimpact.baselines import truth_changed

N, W, HOW_MANY, MAX_CORRECTION, QUANTILE = 200_000, 20, 50, 5, 0.9


def point_check(con, i, theta):
    """One 'recheck': ask the database for this person's bag total and compare with the limit."""
    lo = max(0, i - W + 1)
    total = con.execute("SELECT SUM(a) FROM purchases WHERE i BETWEEN ? AND ?", [lo, i]).fetchone()[0]
    return total > theta


def main():
    rng = random.Random(1)

    # 1. build the table inside DuckDB, then read the amounts back into Python
    con = duckdb.connect()
    con.execute("CREATE TABLE purchases (i INTEGER, a INTEGER)")
    con.execute("SELECT setseed(0.42)")
    con.execute(f"INSERT INTO purchases SELECT i, 1 + CAST(floor(random() * 20) AS INTEGER) "
                f"FROM range({N}) t(i)")
    a = [row[0] for row in con.execute("SELECT a FROM purchases ORDER BY i").fetchall()]

    # 2. the old results (what the pipeline stored before the corrections arrived)
    S, old_flags, _ = simulate(a, W, 10**9, False)
    theta = sorted(S[::50])[int(QUANTILE * (len(S[::50]) - 1))]
    old_flags = [s > theta for s in S]

    # 3. late corrections arrive and are applied to the table (same for every method)
    corr = {}
    for j in rng.sample(range(N), HOW_MANY):
        d = rng.choice([-1, 1]) * rng.randint(1, MAX_CORRECTION)
        corr[j] = max(d, -a[j])
    for j, d in corr.items():
        con.execute("UPDATE purchases SET a = a + ? WHERE i = ?", [d, j])

    truth = truth_changed(a, corr, W, theta, False)
    affected = sorted({i for j in corr for i in range(j, min(N, j + W))})

    # --- method 1: redo everything (one big query over the whole table)
    t0 = time.perf_counter()
    new_flagged = {r[0] for r in con.execute(f"""
        SELECT i FROM (
            SELECT i, SUM(a) OVER (ORDER BY i ROWS BETWEEN {W - 1} PRECEDING AND CURRENT ROW) AS total
            FROM purchases) WHERE total > {theta}""").fetchall()}
    changed_full = {i for i in range(N) if (i in new_flagged) != old_flags[i]}
    t_full = time.perf_counter() - t0

    # --- method 2: old way (recheck everyone whose bag holds a corrected purchase)
    t0 = time.perf_counter()
    changed_old = {i for i in affected if point_check(con, i, theta) != old_flags[i]}
    t_old = time.perf_counter() - t0

    # --- method 3: gap way (recheck only people whose gap is smaller than how far their total moved)
    t0 = time.perf_counter()
    changed_gap, gap_rechecks = set(), 0
    for i in affected:
        shift = sum(d for j, d in corr.items() if max(0, i - W + 1) <= j <= i)
        if old_flags[i]:
            can_flip = -shift >= S[i] - theta
        else:
            can_flip = shift > theta - S[i]
        if can_flip:
            gap_rechecks += 1
            if point_check(con, i, theta) != old_flags[i]:
                changed_gap.add(i)
    t_gap = time.perf_counter() - t0

    assert changed_full == changed_old == changed_gap == truth     # all must be exactly right

    print(f"{N:,} purchases, bag of {W}, {HOW_MANY} corrections, {len(truth)} decisions really changed")
    print(f"redo everything : 1 big query        {t_full * 1000:8.1f} ms")
    print(f"old way         : {len(affected):4d} database rechecks {t_old * 1000:8.1f} ms")
    print(f"gap way         : {gap_rechecks:4d} database rechecks {t_gap * 1000:8.1f} ms")


if __name__ == "__main__":
    main()