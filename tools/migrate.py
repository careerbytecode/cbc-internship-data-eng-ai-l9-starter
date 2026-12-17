"""Migrate stage (Level 8 Deployer): database changes as numbered files in migrations/ (001_..., 002_...), each applied once,
in order, inside a transaction; the table schema_version remembers what ran. Running it again changes nothing (idempotent).
Usage: python tools/migrate.py [database file]   (default data/app.db)"""
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def migrate(db_path, folder=os.path.join(ROOT, "migrations")):
    """Applies the pending migrations. Returns (applied now, schema version after)."""
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    con = sqlite3.connect(db_path)
    try:
        con.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY, name TEXT NOT NULL, applied_at TEXT NOT NULL)")
        con.commit()
        done = {r[0] for r in con.execute("SELECT version FROM schema_version")}
        applied = 0
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".sql") or not name[:3].isdigit():
                continue
            v = int(name[:3])
            if v in done:
                continue
            sql = open(os.path.join(folder, name), encoding="utf-8").read()
            con.executescript("BEGIN;\n" + sql + f"\nINSERT INTO schema_version (version, name, applied_at) VALUES ({v}, '{name}', datetime('now'));\nCOMMIT;")
            applied += 1
        ver = con.execute("SELECT COALESCE(MAX(version), 0) FROM schema_version").fetchone()[0]
        return applied, ver
    finally:
        con.close()


if __name__ == "__main__":
    a, v = migrate(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data", "app.db"))
    print(f"migrate: {a} applied, schema version {v}")
