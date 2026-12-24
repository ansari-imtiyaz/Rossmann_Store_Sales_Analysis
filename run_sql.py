"""Run all queries in sql/rossmann_analysis.sql.  Usage: python run_sql.py"""
import sqlite3
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
db = sqlite3.connect(HERE / "data" / "rossmann.db")

# Load the two CSV files as tables (read as text; the queries convert the types)
for table, file in [("train", "train.csv"), ("store", "store.csv")]:
    path = HERE / "data" / file
    if not path.exists():
        raise SystemExit(f"Missing file: {path}")
    pd.read_csv(path, dtype=str).to_sql(table, db, index=False, if_exists="replace")

# Run the SQL file one statement at a time and print each result
statement = ""
for line in (HERE / "sql" / "rossmann_analysis.sql").read_text(encoding="utf-8").splitlines():
    if line.strip().startswith("--"):
        if line.strip("- "):
            print("\n" + line)
        continue
    statement += line + "\n"
    if sqlite3.complete_statement(statement):
        cursor = db.execute(statement)
        if cursor.description:  # only SELECT queries return rows
            columns = [c[0] for c in cursor.description]
            result = pd.DataFrame(cursor.fetchall(), columns=columns)
            print(result.to_string(index=False, max_rows=40))
        statement = ""
db.commit()
db.close()