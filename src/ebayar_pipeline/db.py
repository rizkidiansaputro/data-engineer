from importlib import resources

import psycopg


def connect(url: str) -> psycopg.Connection:
    return psycopg.connect(url, autocommit=True, connect_timeout=10)


def migrate(conn: psycopg.Connection) -> list[str]:
    """Terapkan file migrations/*.sql yang belum diterapkan, berurutan."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        " versi text PRIMARY KEY, diterapkan_pada timestamptz NOT NULL DEFAULT now())"
    )
    done = {row[0] for row in conn.execute("SELECT versi FROM schema_migrations")}
    applied = []
    files = sorted(
        (f for f in resources.files("ebayar_pipeline").joinpath("migrations").iterdir() if f.name.endswith(".sql")),
        key=lambda f: f.name,
    )
    for f in files:
        if f.name in done:
            continue
        with conn.transaction():
            conn.execute(f.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO schema_migrations (versi) VALUES (%s)", (f.name,))
        applied.append(f.name)
    return applied
