import getpass
import os
from pathlib import Path
import psycopg

REF = "ysafpcpothbhkfjxbccb"
password = getpass.getpass("Supabase database password: ")
with psycopg.connect(
    host=f"db.{REF}.supabase.co",
    port=5432,
    dbname="postgres",
    user="postgres",
    password=password,
    sslmode="require",
) as conn:
    conn.autocommit = True
    sql = Path(__file__).resolve().parents[1] / "supabase" / "migration.sql"
    conn.execute(sql.read_text())
    rows = conn.execute(
        """
        select tablename
        from pg_tables
        where schemaname = 'public'
          and tablename in ('profiles','business_profiles','clients','invoices','invoice_line_items')
        order by tablename
        """
    ).fetchall()
    print("Migration executed successfully")
    print("Tables: " + ", ".join(row[0] for row in rows))
