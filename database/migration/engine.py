import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Iterator


_SCRIPTS_DIR = Path(__file__).parent / "scripts"
_DATA_PATH = Path(__file__).parent / "data/data.sql"


def _apply_step(conn, sql: str, version: int) -> None:
    """Run a migration step as a transaction, with FK-control before commit."""
    conn.execute("PRAGMA foreign_keys = OFF")     # must be done outside the transaction
    try:
        conn.execute("BEGIN")
        for statement in _iter_statements(sql):
            conn.execute(statement)
        conn.execute(f"PRAGMA user_version = {version}")

        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(f"{len(violations)} foreign key-brott efter steget")

        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(
            f"Migrering till version {version} misslyckades: {e}"
        ) from e
    finally:
        conn.execute("PRAGMA foreign_keys = ON")

def _iter_statements(sql: str) -> Iterator[str]:
    """ Split the scripy in complete SQL statements
    This code can handle ; inside the queries.
    """
    statement = ""
    for line in sql.splitlines(keepends=True):
        statement += line
        if sqlite3.complete_statement(statement):
            yield statement.strip()
            statement = ""
    if statement.strip():
        yield statement.strip()  # Last row without ;


def _backup_file(path: str) -> None:
    """Copy the database before each migration."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy2(path, f"{path}.backup_{stamp}")