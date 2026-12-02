from typing import List

from database.connection import Database
from database.utils import get_query, run_query
from entities.kompetenser import Kompetens


def select_all(db: Database) -> List[Kompetens]:
    sql = "SELECT * FROM kompetenser ORDER BY kompetens"
    res = get_query(db=db, sql=sql)
    return [Kompetens(**r) for r in res]


def insert_competency(db: Database, competency: Kompetens) -> int:
    sql = "INSERT INTO kompetenser (kompetens) VALUES (:kompetens)"
    params = {
        'kompetens': competency.kompetens
    }

    new_id = run_query(db, sql, params)
    return new_id


def update_competency(db: Database, competency: Kompetens) -> None:
    sql = "UPDATE kompetenser SET kompetens = :kompetens WHERE id= :id"
    params = {
        'id': competency.id,
        'kompetens': competency.kompetens
    }
    run_query(db, sql, params)


def delete_competency(db: Database, competency: Kompetens) -> None:
    sql = "DELETE FROM kompetenser WHERE id= :id"
    params = {
        'id': competency.id,
    }
    run_query(db, sql, params)