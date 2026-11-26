from database.connection import Database
from database.utils import get_query, run_query
from entities.plutonsbefattning_type import PlatoonPositionType


def select_types(db: Database) -> list[PlatoonPositionType]:
    sql = "SELECT id, type, sorteringsordning FROM plutonsbefattning_type ORDER BY sorteringsordning"
    res = get_query(db=db, sql=sql)

    return [PlatoonPositionType(**dict(r)) for r in res]


def insert_type(db: Database, new_type:str) -> int:
    sql = ("INSERT INTO plutonsbefattning_type (type, sorteringsordning) "
           "VALUES (?, COALESCE((SELECT MAX(sorteringsordning) + 1 FROM plutonsbefattning_type), 1))")
    new_id = run_query(db, sql, (new_type,))
    return new_id


def update_type_name(db: Database, _id: int, new_name: str) -> None:
    sql = "UPDATE plutonsbefattning_type SET type=? WHERE id=?"
    run_query(db, sql, (new_name, _id))


def delete_area(db: Database, _id: int) -> None:
    """
    Delete a type from the table plutonsbefattning_type
    :param db: A database connection
    :param _id: The id of the unit in the database
    :return: None
    """
    # We need to update the sort order for all units with a higher value than the one that is being removed.
    sql_update_srt = ('UPDATE plutonsbefattning_type '
                      'SET sorteringsordning = sorteringsordning - 1 '
                      'WHERE '
                      'sorteringsordning > (SELECT sorteringsordning FROM plutonsbefattning_type WHERE id = ?)')
    sql = "DELETE FROM plutonsbefattning_type WHERE id=?"
    run_query(db, sql_update_srt, (_id,))
    run_query(db, sql, (_id,))

def move_up(db: Database, _id:int):
    sql = ("UPDATE plutonsbefattning_type SET sorteringsordning = CASE "
           "WHEN id = :id THEN MIN(sorteringsordning - 1, (SELECT COUNT(id) FROM plutonsbefattning_type)) "
           "WHEN sorteringsordning = (SELECT sorteringsordning - 1 FROM plutonsbefattning_type WHERE id = :id) THEN MAX(sorteringsordning + 1, 1) "
           "ELSE sorteringsordning "
           "END"
           )
    params = {
        'id': _id,
    }
    run_query(db=db, sql=sql, params=params)

def move_down(db: Database, _id:int):
    sql = ("UPDATE plutonsbefattning_type SET sorteringsordning = CASE "
           "WHEN id = :id THEN MIN(sorteringsordning + 1, (SELECT COUNT(id) FROM plutonsbefattning_type)) "
           "WHEN sorteringsordning = (SELECT sorteringsordning + 1 FROM plutonsbefattning_type WHERE id = :id) THEN MAX(sorteringsordning - 1, 1) "
           "ELSE sorteringsordning "
           "END"
           )
    params = {
        'id': _id,
    }
    run_query(db=db, sql=sql, params=params)