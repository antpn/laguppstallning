from database.connection import Database
from database.utils import get_query, run_query
from entities.plutonsbefattningar import PositionsAndId, Plutonsbefattningar


def select_available_positions(db: Database) -> list[PositionsAndId]:
    sql = "SELECT id, befattning FROM plutonsbefattningar ORDER BY befattning"
    res = get_query(db=db, sql=sql)

    return [PositionsAndId(**dict(r)) for r in res]

def select_position(db: Database, _id: int) -> Plutonsbefattningar:
    sql = "SELECT id, befattning, type_id FROM plutonsbefattningar WHERE id = ?"

    params = (_id,)
    res = get_query(db=db, sql=sql, params=params)[0]

    return Plutonsbefattningar(**res)


def insert_position(db: Database, data: Plutonsbefattningar) -> int:
    """
    Insert a new position in the plutonsbefattningar table.
    :param db: A database connection
    :param data: The new position to add
    :return: The id of the position in the plutonsbefattningar table
    """

    sql = 'INSERT INTO plutonsbefattningar (befattning, type_id) VALUES (?, ?)'
    params = (data.befattning, data.type_id)
    new_id = run_query(db=db, sql=sql, params=params)

    return new_id


def update_position(db: Database, data: Plutonsbefattningar):
    """
    Update a position in the plutonsbefattningar table.
    :param db: A database connection
    :param data: Data for the position to update
    :return: None
    """
    sql = 'UPDATE plutonsbefattningar SET befattning = ?, type_id = ? WHERE id = ?'
    params = (data.befattning, data.type_id, data.id)
    run_query(db=db, sql=sql, params=params)


def delete_avail_position(db: Database, position_id: int):
    """
    Delete a position in the plutonsbefattningar table.
    :param db: A database connection
    :param position_id: The id of the position to delete
    :return: None
    """
    sql = 'DELETE FROM plutonsbefattningar WHERE id = ?'
    params = (position_id,)
    run_query(db=db, sql=sql, params=params)
