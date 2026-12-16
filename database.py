import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
SCHEMA_PATH = BASE_DIR / "schema.sql"
DEFAULT_DB_PATH = BASE_DIR / "magnet_qa.db"

def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding = "utf-8")
    with get_connection(db_path) as conn:
        conn.executescript(schema_sql)

if __name__ == "__main__":
    init_db()
    with get_connection() as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name;"
        ).fetchall()

    table_names = [row["name"] for row in tables]
    print("Database ready. Tables created", table_names)