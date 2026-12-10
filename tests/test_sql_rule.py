import random

import duckdb

from corrimpact.rule import simulate


def sql_totals(a, w):
    con = duckdb.connect()
    con.execute("CREATE TABLE purchases (i INTEGER, a INTEGER)")
    con.executemany("INSERT INTO purchases VALUES (?, ?)", list(enumerate(a)))
    rows = con.execute(f"""
        SELECT SUM(a) OVER (ORDER BY i ROWS BETWEEN {w - 1} PRECEDING AND CURRENT ROW)
        FROM purchases ORDER BY i
    """).fetchall()
    return [r[0] for r in rows]


def test_sql_rule_matches_python_rule():
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 40)
        w = rng.randint(1, 8)
        a = [rng.randint(1, 20) for _ in range(n)]
        assert sql_totals(a, w) == simulate(a, w, 10**9, False)[0]