import random
import statistics
import sys
import time

import duckdb

W, HOW_MANY, MAX_CORRECTION, QUANTILE = 20, 50, 5, 0.9


def median_ms(fn, repeats=3):
    """Run fn a few times and return the median time in ms, plus the result."""
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        result = fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times) * 1000, result


def run(n):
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
    for j in rng.sample(range(n), HOW_MANY):
        a = con.execute("SELECT a FROM purchases WHERE i = ?", [j]).fetchone()[0]
        d = rng.choice([-1, 1]) * rng.randint(1, MAX_CORRECTION)
        corr[j] = max(d, -a)
    for j, d in corr.items():
        con.execute("UPDATE purchases SET a = a + ? WHERE i = ?", [d, j])
    affected = sorted({i for j in corr for i in range(j, min(n, j + W))})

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
            shift = sum(d for j, d in corr.items() if max(0, i - W + 1) <= j <= i)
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

    t_full, (c_full, _) = median_ms(redo_everything)
    t_old, (c_old, n_old) = median_ms(old_way)
    t_gap, (c_gap, n_gap) = median_ms(gap_way)
    assert c_full == c_old == c_gap          # all three must find exactly the same decisions

    print(f"{n:>11,} | {t_full:9.1f} ms | {t_old:9.1f} ms ({n_old:4d}) | "
          f"{t_gap:9.1f} ms ({n_gap:3d}) | {len(c_full):3d}")


if __name__ == "__main__":
    sizes = [int(x) for x in sys.argv[1:]] or [200_000, 2_000_000]
    print("  purchases | redo everything | old way (rechecks) | gap way (rechecks) | really changed")
    for size in sizes:
        run(size)