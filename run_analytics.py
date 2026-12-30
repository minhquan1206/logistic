import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("data/output/logistics.db")
SQL_PATH = Path("sql/views.sql")
EXPORT_DIR = Path("exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
conn.executescript(SQL_PATH.read_text(encoding="utf-8"))

for view in ("v_margin_by_booking", "v_facility_detention_sla", "v_fleet_efficiency"):
    df = pd.read_sql_query(f"SELECT * FROM {view}", conn)
    df.to_csv(EXPORT_DIR / f"{view}.csv", index=False)
    print(f"Exported {view}: {len(df)} rows")

conn.close()
