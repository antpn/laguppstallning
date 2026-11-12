from typing import List

from database.connection import Database
from database.utils import get_query, generate_insert, run_query, generate_update
from entities.priobefattningar import PositionsInComboBox, Priobefattningar, PriobefattningarPersonal


def select_priobefattningar(db: Database) -> List[Priobefattningar]:
    """
    Select all from the table priobefattningar
    :param db: A database object
    :return: A list of Priobefattningar
    """
    sql = 'SELECT * FROM priobefattningar ORDER BY befattnings_id'
    res = get_query(db=db, sql=sql)
    return [Priobefattningar(**r) for r in res]


def select_priobefattning(db: Database, position_id: int) -> Priobefattningar | None:
    """
    Select a specific position from the table priobefattningar
    :param position_id:
    :param db: A database object
    :return: A Priobefattningar instance
    """
    sql = 'SELECT * FROM priobefattningar WHERE id = ?'
    res = get_query(db=db, sql=sql, params=(position_id,))
    if len(res) == 0:
        return None
    else:
        return Priobefattningar(**res[0])


def get_select_list(db: Database) -> List[PositionsInComboBox]:
    sql = "SELECT befattnings_id || ' ' || befattning, id FROM priobefattningar ORDER BY befattnings_id"
    res = get_query(db=db, sql=sql)
    return [PositionsInComboBox(id=int(r[1]), position=str(r[0])) for r in res]


def insert_position(db: Database, position: Priobefattningar) -> int:
    sql, params = generate_insert(position, "priobefattningar")
    new_id = run_query(db, sql, params)
    return new_id


def update_position(db: Database, position: Priobefattningar) -> None:
    sql, params = generate_update(position, "priobefattningar")
    run_query(db, sql, params)


def delete_position(db: Database, position_id: int):
    sql = 'DELETE FROM priobefattningar WHERE id = ?'
    run_query(db, sql, (position_id,))


def get_prio_position_for_person(db: Database, person_id: int) -> Priobefattningar | None:
    """
    Get a PRIO position for a specific person, if he/she has one.
    :param db: A database connection
    :param person_id: The id of the person
    :return: A Priobefattningar instance if the person has a prio position, else None
    """

    sql = ("SELECT prio.* FROM priobefattningar AS prio "
           "INNER JOIN personal AS p ON prio.id = p.befattning_prio "
           "WHERE p.id = ?")
    res = get_query(db=db, sql=sql, params=(person_id,))
    if len(res) == 0:
        return None
    else:
        return Priobefattningar(**res[0])


def select_prio_positions_and_persons(db: Database) -> List[PriobefattningarPersonal]:
    sql = (
        "SELECT "
            "b.id, b.befattnings_id, b.befattning AS prio_befattning, p.fodelsedatum, "
            "p.efternamn || ' ' || p.fornamn AS namn, p.i_befattning_sedan, pb.befattning AS plut_befattning "
        "FROM priobefattningar AS b "
        "LEFT JOIN personal AS p ON b.id = p.befattning_prio "
        "LEFT JOIN plutonsbefattningar_personal AS pbp ON p.id = pbp.personal_id "
        "LEFT JOIN plutonsbefattningar AS pb ON pb.id = pbp.befattning_id "
        "ORDER BY b.befattnings_id"
    )
    res = get_query(db=db, sql=sql)
    return [PriobefattningarPersonal(**r) for r in res]