from pathlib import Path
from ai_dba.db import connection
sql = Path("sql/schema.sql").read_text(encoding="utf-8")
with connection() as conn:
    with conn.cursor() as cur:
        cur.execute(sql)
print("Database schema and synthetic data initialized.")
