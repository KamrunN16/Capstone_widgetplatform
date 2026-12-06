from pathlib import Path

from app.db import get_conn

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def main():
    conn = get_conn()
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            "name TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )
        conn.commit()
        done = {r["name"] for r in conn.execute("SELECT name FROM schema_migrations").fetchall()}

        applied = 0
        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            if path.name in done:
                continue
            conn.execute(path.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,))
            conn.commit()
            print(f"applied {path.name}")
            applied += 1

        if applied == 0:
            print("nothing to apply, database is up to date")
    finally:
        conn.close()


if __name__ == "__main__":
    main()