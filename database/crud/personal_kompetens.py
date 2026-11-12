from dataclasses import asdict
from typing import List

from database.connection import Database
from database.utils import get_query, run_query
from entities.kompetenser import PersonalKompetenserView, Kompetens, PersonalKompetens


def select_person(db: Database, personal_id: int) -> List[PersonalKompetenserView]:
    sql = """
    SELECT 
        p.id AS personal_id,
        kompetenser.id AS kompetens_id,
        kompetenser.kompetens,
        k.year,
        k.giltig, 
        k.kommentar
    FROM personal_kompetens AS k
    INNER JOIN personal AS p ON p.id = k.personal_id
    LEFT JOIN kompetenser ON kompetenser.id = k.kompetens_id
    WHERE personal_id = ?
    """
    res = get_query(db=db, sql=sql, params=(personal_id,))
    if len(res) == 0:
        return []
    else:
        return [PersonalKompetenserView(**r) for r in res]


def get_types(db: Database) -> List[Kompetens]:
    sql = "SELECT * FROM kompetenser"
    res = get_query(db=db, sql=sql)
    if len(res) == 0:
        return []
    else:
        return [Kompetens(**r) for r in res]


def personal_kompentens_update(db: Database, kompetens_id: int, competency: PersonalKompetens):
    sql = (
        "UPDATE personal_kompetens "
        "SET "
        "kompetens_id = :kompetens_id, "
        "year = :year, "
        "giltig = :giltig, "
        "kommentar = :kommentar "
        "WHERE personal_id = :personal_id AND kompetens_id = :old_kompetens_id"
    )
    params = asdict(competency)
    params['old_kompetens_id'] = kompetens_id
    run_query(db=db, sql=sql, params=params)

def personal_kompentens_insert(db: Database, competency: PersonalKompetens):
    sql = (
        "INSERT INTO personal_kompetens (personal_id, kompetens_id, year, giltig, kommentar)"
        "VALUES (:personal_id, :kompetens_id, :year, :giltig, :kommentar)"
    )
    params = asdict(competency)
    run_query(db=db, sql=sql, params=params)


def personal_kompentens_delete(db:Database, competency: PersonalKompetens):
    sql = "DELETE FROM personal_kompetens WHERE personal_id = :personal_id AND kompetens_id = :kompetens_id"
    params = {"personal_id": competency.personal_id, "kompetens_id": competency.kompetens_id}
    run_query(db=db, sql=sql, params=params)