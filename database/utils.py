from dataclasses import asdict
from typing import Any, Sequence

from database.connection import Database
from entities.entities import Entity

def parse_filter_with_none(column:str, items:list) -> tuple[str, tuple]:
    """
    Takes a list of items and returns a list of items that should be filtered in a IN clause
    and returns WHERE part of the query. If there is a None in the list a OR column IS NULL is added at the end of
    the string.
    :param column: The name of the column to be filtered.
    :param items: The list of items to be filtered.
    :return: A tuple with the WHERE of the query, e.g. 'WHERE id IN (?, ?) OR id IS NULL' and the parameters,
    where None is removed.
    """
    if None in items:
        items.remove(None)
        none_filer = " OR e.id IS NULL"
    else:
        none_filer = ""

    placeholders = ", ".join("?" * len(items)) # Create `?` for the filter params

    return f"WHERE {column} IN ({placeholders}){none_filer}", tuple(items)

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
    """
    Generate an insert sql string
    :param data_model: The data model with its data to be inserted
    :param target: The name of the target table
    :return: A tuple with the insert sql string and a tuple with the insert parameters
    """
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