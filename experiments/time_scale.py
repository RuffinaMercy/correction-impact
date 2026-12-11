import bisect
import csv
import os
import random
import statistics
import sys
import time

import duckdb

W, HOW_MANY, MAX_CORRECTION, QUANTILE = 20, 50, 5, 0.9
REPEATS = 5
RESULTS = os.path.join(os.path.dirname(__file__), "results", "timing.csv")


def timed(fn, repeats=REPEATS):
    """Run fn several times. Return (median, min, max) in ms, plus the last result."""
    times = []
    result = None
    for _ in range(repeats):
        t0 = time.perf_counter()
        result = fn()
        times.append((time.perf_counter() - t0) * 1000)
    return statistics.median(times), min(times), max(times), result


def fmt(t):
    if t is None:
        return "     skipped    "
    return f"{t[0]:8.1f} [{t[1]:.0f}-{t[2]:.0f}]"


def run(n, run_id, how_many=HOW_MANY, skip_old=False):
    rng = random.Random(1)
    con = duckdb.connect()
    con.execute("CREATE TABLE purchases (i INTEGER, a INTEGER)")
    con.execute("SELECT setseed(0.42)")
    con.execute(f"INSERT INTO purchases SELECT i, 1 + CAST(floor(random() * 20) AS INTEGER) "
                f"FROM range({n}) t(i)")

    # the results stored BEFORE the corrections arrived (kept in the database)
    con.execute(f"""CREATE TABLE old_results AS
        SELECT i, SUM(a) OVER (ORDER BY i ROWS BETWEEN {W - 1} PRECEDING AND CURRENT ROW) AS total
        FROM purchases""")
    theta = int(con.execute(f"SELECT quantile_cont(total, {QUANTILE}) FROM old_results").fetchone()[0])

    # late corrections arrive and are applied to the table (same for every method)
    corr = {}
    for j in rng.sample(range(n), how_many):
        a = con.execute("SELECT a FROM purchases WHERE i = ?", [j]).fetchone()[0]
        d = rng.choice([-1, 1]) * rng.randint(1, MAX_CORRECTION)
        corr[j] = max(d, -a)
    for j, d in corr.items():
        con.execute("UPDATE purchases SET a = a + ? WHERE i = ?", [d, j])
    affected = sorted({i for j in corr for i in range(j, min(n, j + W))})

    # running totals of the corrections, so "how far did this person's total move?" is one lookup
    positions = sorted(corr)
    prefix = [0]
    for j in positions:
        prefix.append(prefix[-1] + corr[j])

    def shift_for(i):
        lo = max(0, i - W + 1)
        left = bisect.bisect_left(positions, lo)
        right = bisect.bisect_right(positions, i)
        return prefix[right] - prefix[left]

    def old_totals():
        ids = ",".join(map(str, affected))
        return dict(con.execute(f"SELECT i, total FROM old_results WHERE i IN ({ids})").fetchall())

    def point_total(i):
        lo = max(0, i - W + 1)
        return con.execute("SELECT SUM(a) FROM purchases WHERE i BETWEEN ? AND ?", [lo, i]).fetchone()[0]

    def redo_everything():
        rows = con.execute(f"""
            SELECT n.i FROM (
                SELECT i, SUM(a) OVER (ORDER BY i ROWS BETWEEN {W - 1} PRECEDING AND CURRENT ROW) AS total
                FROM purchases) n
            JOIN old_results o ON o.i = n.i
            WHERE (n.total > {theta}) != (o.total > {theta})""").fetchall()
        return {r[0] for r in rows}, 1

    def old_way():
        ot = old_totals()
        changed = {i for i in affected if (point_total(i) > theta) != (ot[i] > theta)}
        return changed, len(affected)

    def gap_way():
        ot = old_totals()
        changed, rechecks = set(), 0
        for i in affected:
            shift = shift_for(i)
            was_flagged = ot[i] > theta
            if was_flagged:
                can_flip = -shift >= ot[i] - theta
            else:
                can_flip = shift > theta - ot[i]
            if can_flip:
                rechecks += 1
                if (point_total(i) > theta) != was_flagged:
                    changed.add(i)
        return changed, rechecks

    def incremental_way():
        # no recheck at all: for a sum, new total = stored old total + how far it moved
        ot = old_totals()
        changed = set()
        for i in affected:
            new_total = ot[i] + shift_for(i)
            if (new_total > theta) != (ot[i] > theta):
                changed.add(i)
        return changed, 0

    full = timed(redo_everything)
    old = None if skip_old else timed(old_way)
    gap = timed(gap_way)
    inc = timed(incremental_way)
    c_full, c_gap, c_inc = full[3][0], gap[3][0], inc[3][0]
    assert c_full == c_gap == c_inc          # the methods must find exactly the same decisions
    if old is not None:
        assert old[3][0] == c_full
    n_old = old[3][1] if old is not None else 0
    n_gap = gap[3][1]

    print(f"{n:>11,} | {how_many:>5} | {fmt(full)} | {fmt(old)} ({n_old:5d}) | "
          f"{fmt(gap)} ({n_gap:4d}) | {fmt(inc)} | {len(c_full):4d}")

    os.makedirs(os.path.dirname(RESULTS), exist_ok=True)
    new_file = not os.path.exists(RESULTS)
    with open(RESULTS, "a", newline="") as f:
        out = csv.writer(f)
        if new_file:
            out.writerow(["run_id", "n", "corrections", "method", "median_ms", "min_ms", "max_ms",
                          "rechecks", "changed"])
        for name, t, k in (("redo_everything", full, 1), ("old_way", old, n_old), ("gap_way", gap, n_gap),
                           ("incremental", inc, 0)):
            if t is None:
                continue
            out.writerow([run_id, n, how_many, name, round(t[0], 1), round(t[1], 1), round(t[2], 1),
                          k, len(c_full)])


if __name__ == "__main__":
    args = sys.argv[1:]
    skip_old = "--skip-old" in args
    args = [x for x in args if x != "--skip-old"]
    corrections = [HOW_MANY]
    if "--corrections" in args:
        k = args.index("--corrections")
        corrections = [int(x) for x in args[k + 1:]]
        args = args[:k]
    sizes = [int(x) for x in args] or [200_000, 2_000_000]
    run_id = time.strftime("%Y%m%d-%H%M%S")
    print(f"  purchases | corr. |   redo everything [min-max] |   old way [min-max] (rechecks) |"
          f"   gap way [min-max] (rechecks) |   incremental [min-max] | changed   (median of {REPEATS} runs, ms)")
    for size in sizes:
        for how_many in corrections:
            run(size, run_id, how_many, skip_old)