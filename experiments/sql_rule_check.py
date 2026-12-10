import os
import sys

import duckdb

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from corrimpact.rule import simulate

A = [40, 30, 25, 20, 45]
W, THETA = 3, 100

con = duckdb.connect()                       # a small database that lives in memory
con.execute("CREATE TABLE purchases (i INTEGER, a INTEGER)")
con.executemany("INSERT INTO purchases VALUES (?, ?)", list(enumerate(A)))

rows = con.execute(f"""
    SELECT i,
           SUM(a) OVER (ORDER BY i ROWS BETWEEN {W - 1} PRECEDING AND CURRENT ROW) AS total
    FROM purchases
    ORDER BY i
""").fetchall()

sql_totals = [total for _, total in rows]
python_totals = simulate(A, W, THETA, False)[0]

print("SQL totals   :", sql_totals)
print("Python totals:", python_totals)
print("same?        :", sql_totals == python_totals)