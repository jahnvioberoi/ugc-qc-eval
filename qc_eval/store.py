"""SQLite verdict storage and deduplicated full-outer-join comparison."""
import sqlite3

SCHEMA = """
CREATE TABLE labels   (item_id TEXT PRIMARY KEY, text TEXT, label TEXT);
CREATE TABLE verdicts (item_id TEXT, model TEXT, verdict TEXT, run_seq INTEGER);
"""

COMPARE_SQL = """
WITH latest AS (
  SELECT item_id, model, verdict,
         ROW_NUMBER() OVER (PARTITION BY item_id, model ORDER BY run_seq DESC) AS rn
  FROM verdicts
),
v AS (SELECT item_id, model, verdict FROM latest WHERE rn = 1)
SELECT COALESCE(a.item_id, b.item_id) AS item_id,
       l.text, l.label AS truth,
       a.verdict AS legacy, b.verdict AS candidate
FROM (SELECT * FROM v WHERE model = 'legacy') AS a
FULL OUTER JOIN
     (SELECT * FROM v WHERE model = 'candidate') AS b
  ON a.item_id = b.item_id
LEFT JOIN labels l ON l.item_id = COALESCE(a.item_id, b.item_id)
ORDER BY item_id;
"""


def connect():
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def load_labels(con, items):
    con.executemany("INSERT INTO labels VALUES (?,?,?)",
                    [(i["item_id"], i["text"], i["label"]) for i in items])


def record(con, model, fn, items, run_seq=1):
    rows = [(i["item_id"], model, fn(i["text"]), run_seq) for i in items]
    con.executemany("INSERT INTO verdicts VALUES (?,?,?,?)", rows)


def compare(con):
    return [dict(r) for r in con.execute(COMPARE_SQL)]
