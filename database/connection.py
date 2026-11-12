from enum import Enum
from pathlib import Path

import sqlcipher3
from PySide6.QtWidgets import QMessageBox
from sqlcipher3 import Connection

from database.migration.engine import _backup_file, _SCRIPTS_DIR, _apply_step, _DATA_PATH, _iter_statements
from database.migration.registry import TARGET_VERSION, MIGRATIONS

EXPECTED_APP_ID = 0x4C414755  # "LAGU" – A magical number to varify our DB

class DatabaseStatus(Enum):
    OK = 1
    NOT_OUR_FILE = 2  # fel application_id
    TOO_NEW = 3  # databasens version > programmets
    WRONG_PASSWORD = 4


class DatabaseException(Exception):
    def __init__(self, message: str, msg_title: str = "") -> None:
        super().__init__(message)
        self.msg_title = msg_title
        self.message = message


class DatabaseCreationException(DatabaseException):
    pass

class DatabaseValidationException(DatabaseException):
    pass


class Database:

    def __init__(self, db_path):
        self.db_path = db_path
        self._key: str | None = None

    @property
    def key(self) -> str | None:
        return self._key

    def set_key(self, key: str) -> None:
        """Set the encryption key for this database."""
        self._key = key

    def set_new_database(self, db: "Database") -> None:
        """Overwrite the current database settings with the settings for another database."""
        self.db_path = db.db_path
        self._key = db.key

    def connect(self) -> Connection:
        conn = sqlcipher3.connect(self.db_path)
        conn.row_factory = sqlcipher3.Row
        if self._key is not None:
            _key_pragma(conn, "key", self._key)  # Set key before everything else
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def key_ok(self) -> bool:
        """Test the connection with a key – wrong key gives an error at first read."""
        try:
            conn = self.connect()
            try:
                conn.execute("SELECT count(*) FROM sqlite_master")
            finally:
                conn.close()
            return True
        except Exception:
            return False

    @staticmethod
    def unlock_and_validate(path, key) -> "Database":
        """
        Generate a database based on a path and a key. The key should have been validated before.
        :param path: The path to the database.
        :param key: The encryption key for this database.
        :return: A new database object.
        """
        db = Database(path)
        db.set_key(key)
        if not db.key_ok():
            raise DatabaseException(message="Lösenordet till databasen är inte giltig",
                                    msg_title="Felaktigt lösenord")

        status = db.validate_and_migrate()
        if status is DatabaseStatus.NOT_OUR_FILE:
            raise DatabaseValidationException(message="Filen är inte en laguppställningsdatabas.", msg_title="Fel fil")
        if status is DatabaseStatus.TOO_NEW:
            DatabaseValidationException(
                message="Databasen är skapad med en nyare programversion.\nUppdatera programmet.",
                msg_title="För ny databas")
        return db

    @staticmethod
    def create_new_database(path, key) -> "Database":
        db = Database(path)
        db.set_key(key)
        db.migrate()
        # Insert testing data if it exists
        db._insert_data()
        return db

    def validate_and_migrate(self) -> DatabaseStatus:
        """Control the database version and migration."""
        conn = self.connect()
        try:
            app_id = conn.execute("PRAGMA application_id").fetchone()[0]
            if app_id != EXPECTED_APP_ID:
                return DatabaseStatus.NOT_OUR_FILE

            version = conn.execute("PRAGMA user_version").fetchone()[0]
        finally:
            conn.close()

        if version > TARGET_VERSION:
            return DatabaseStatus.TOO_NEW

        if version < TARGET_VERSION:
            _backup_file(self.db_path)
            self.migrate()  # chain: version → TARGET_VERSION

        return DatabaseStatus.OK

    def migrate(self) -> None:
        """Migrate the dataabase from current version to the target version,
        reading the sql scripts in the scripts directory."""
        conn = self.connect()
        try:
            current = conn.execute("PRAGMA user_version").fetchone()[0]
            while current < TARGET_VERSION:
                nxt = current + 1
                sql = (_SCRIPTS_DIR / MIGRATIONS[nxt].up).read_text(encoding="utf-8")
                _apply_step(conn, sql, nxt)
                current = nxt
        finally:
            conn.close()

    def _insert_data(self) -> None:
        """Insert test data if it exists. The file is gitignored and not pushed to github."""
        data_path = Path(_DATA_PATH)
        if not data_path.exists():
            return
        conn = self.connect()
        try:
            sql = _DATA_PATH.read_text(encoding="utf-8")
            conn.execute("BEGIN")
            for statement in _iter_statements(sql):
                conn.execute(statement)
            conn.commit()
        except Exception as e:
            conn.rollback()  # all or nothing
            print(f"Testdata hoppades över: {e}")  # Show the error but don't crash
        finally:
            conn.close()

def _key_pragma(conn, pragma: str, key: str) -> None:
    """Run PRAGMA key/rekey with escaped key.
    sqlcipher3 does not support ?-bindning in PRAGMA."""
    escaped = key.replace("'", "''")
    conn.execute(f"PRAGMA {pragma} = '{escaped}'")
