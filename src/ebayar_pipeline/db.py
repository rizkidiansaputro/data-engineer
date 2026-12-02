# from importlib import resources

# import psycopg


# def connect(url: str) -> psycopg.Connection:
#     return psycopg.connect(url, autocommit=True, connect_timeout=10)


# def migrate(conn: psycopg.Connection) -> list[str]:
#     """Terapkan file migrations/*.sql yang belum diterapkan, berurutan."""
#     conn.execute(
#         "CREATE TABLE IF NOT EXISTS schema_migrations ("
#         " versi text PRIMARY KEY, diterapkan_pada timestamptz NOT NULL DEFAULT now())"
#     )
#     done = {row[0] for row in conn.execute("SELECT versi FROM schema_migrations")}
#     applied = []
#     files = sorted(
#         (f for f in resources.files("ebayar_pipeline").joinpath("migrations").iterdir() if f.name.endswith(".sql")),
#         key=lambda f: f.name,
#     )
#     for f in files:
#         if f.name in done:
#             continue
#         with conn.transaction():
#             conn.execute(f.read_text(encoding="utf-8"))
#             conn.execute("INSERT INTO schema_migrations (versi) VALUES (%s)", (f.name,))
#         applied.append(f.name)
#     return applied

import os
import glob
from pathlib import Path
import psycopg

def get_db_url() -&gt; str:
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL environment variable is not set")
    return db_url

def get_connection():
    return psycopg.connect(get_db_url(), autocommit=False)

def run_migrations(conn):
    """Menjalankan file migrasi SQL secara berurutan."""
    migrations_dir = Path(__file__).parent / "migrations"
    sql_files = sorted(glob.glob(str(migrations_dir / "*.sql")))
    
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        conn.commit()
        
        for sql_file in sql_files:
            filename = Path(sql_file).name
            cur.execute("SELECT 1 FROM schema_migrations WHERE filename = %s", (filename,))
            if cur.fetchone() is None:
                with open(sql_file, "r", encoding="utf-8") as f:
                    sql_content = f.read()
                cur.execute(sql_content)
                cur.execute("INSERT INTO schema_migrations (filename) VALUES (%s)", (filename,))
                conn.commit()