from dataclasses import asdict
from typing import Any, Sequence

from database.connection import Database
from entities.entities import Entity


def get_query(db: Database, sql: str, params: Sequence[Any] = ()):
    conn = db.connect()
    try:
        cur = conn.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()


def run_query(db: Database, sql:str, params: Sequence[Any] = ()):
    conn = db.connect()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def generate_insert(data_model: Entity, target: str) -> tuple[str, tuple[str, ...]]:
    d = asdict(data_model)
    d.pop("id")  # id sätts av databasen, ta bort det
    columns = ", ".join(d.keys())  # "namn, befattning"
    value_placeholders = ", ".join("?" * len(d))  # "?, ?"
    sql = f"INSERT INTO {target} ({columns}) VALUES ({value_placeholders})"

    return sql, tuple(d.values())

def generate_update(data_model: Entity, target: str) -> tuple[str, tuple[str, ...]]:
    d = asdict(data_model)
    id_varde = d.pop("id")
    set_vals = ", ".join(f"{k} = ?" for k in d.keys())
    sql = f"UPDATE {target} SET {set_vals} WHERE id = {id_varde}"
    return sql, tuple(d.values())