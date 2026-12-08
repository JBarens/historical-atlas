"""Build the SQLite database for exercise 0.2 from the public corpus (infrastructure, class C)."""
import json
import sqlite3
from pathlib import Path

R = Path.home() / "personal/historical-atlas"
db = R / "practicum2/ex02/hansard.db"
db.unlink(missing_ok=True)
con = sqlite3.connect(db)
con.executescript("""
CREATE TABLE speeches (
  doc_id   TEXT PRIMARY KEY,
  date     TEXT NOT NULL,          -- ISO yyyy-mm-dd
  house    TEXT NOT NULL CHECK (house IN ('commons','lords')),
  speaker  TEXT NOT NULL,
  debate_title TEXT NOT NULL,
  words    INTEGER NOT NULL
);
CREATE TABLE speech_cases (
  doc_id TEXT NOT NULL REFERENCES speeches(doc_id),
  case_name TEXT NOT NULL,
  PRIMARY KEY (doc_id, case_name)
);
""")
n = 0
for line in (R / "backend/data/corpus/hansard_speeches.jsonl").open(encoding="utf-8"):
    d = json.loads(line)
    con.execute("INSERT INTO speeches VALUES (?,?,?,?,?,?)",
                (d["doc_id"], d["date"], d["house"], d["speaker"].strip(), d["debate_title"], len(d["text"].split())))
    for c in d.get("cases") or []:
        con.execute("INSERT INTO speech_cases VALUES (?,?)", (d["doc_id"], c))
    n += 1
con.commit()
print(n, con.execute("select count(*) from speech_cases").fetchone()[0])
