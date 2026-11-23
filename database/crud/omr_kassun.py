from database.connection import Database
from database.utils import get_query, run_query
from entities.omr_kassun import AreaWeapons
from gui.views.utils import NewPositions


def select_all(db: Database) -> list[AreaWeapons]:
    sql = "SELECT * FROM omr_kassun ORDER BY sorteringsordning"
    res = get_query(db=db, sql=sql)
    return [AreaWeapons(**r) for r in res]


def update_sort_order(db: Database, new_positions: list[NewPositions]):
    """
    Update the sort order of the table omr_kassun
    :param db: A database connection
    :param new_positions: A list of new positions together with their sort order
    :return: None
    """

    sql = "UPDATE omr_kassun SET sorteringsordning=? WHERE id=?"

    conn = db.connect()
    try:
        for _id, position in new_positions:
            conn.execute(sql, (position, _id))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def insert_area(db: Database, new_area:str) -> int:
    """
    Insert a new area into the table omr_kassun
    :param db: A database connection
    :param new_area: The name of tha new area
    :return: The id of the new area
    """

    sql = ("INSERT INTO omr_kassun (omrade, sorteringsordning) "
           "VALUES (?, COALESCE((SELECT MAX(sorteringsordning) + 1 FROM omr_kassun), 1))")
    new_id = run_query(db, sql, (new_area,))
    return new_id


def update_omrade_name(db: Database, _id:int, new_name:str):
    sql = "UPDATE omr_kassun SET omrade=? WHERE id=?"
    run_query(db, sql, (new_name, _id))


def delete_area(db: Database, _id:int):
    """
    Delete a unit from the table underenheter
    :param db: A database connection
    :param _id: The id of the unit in the database
    :return: None
    """
    # We need to update the sort order for all units with a higher value than the one that is being removed.
    sql_update_srt = ('UPDATE omr_kassun '
                      'SET sorteringsordning = sorteringsordning - 1 '
                      'WHERE '
                      'sorteringsordning > (SELECT sorteringsordning FROM omr_kassun WHERE id = ?)')
    sql = "DELETE FROM omr_kassun WHERE id=?"
    run_query(db, sql_update_srt, (_id,))
    run_query(db, sql, (_id,))

def move_up(db: Database, _id:int):
    sql = ("UPDATE omr_kassun SET sorteringsordning = CASE "
           "WHEN id = :id THEN MIN(sorteringsordning - 1, (SELECT COUNT(id) FROM omr_kassun)) "
           "WHEN sorteringsordning = (SELECT sorteringsordning - 1 FROM omr_kassun WHERE id = :id) THEN MAX(sorteringsordning + 1, 1) "
           "ELSE sorteringsordning "
           "END"
           )
    params = {
        'id': _id,
    }
    run_query(db=db, sql=sql, params=params)

def move_down(db: Database, _id:int):
    sql = ("UPDATE omr_kassun SET sorteringsordning = CASE "
           "WHEN id = :id THEN MIN(sorteringsordning + 1, (SELECT COUNT(id) FROM omr_kassun)) "
           "WHEN sorteringsordning = (SELECT sorteringsordning + 1 FROM omr_kassun WHERE id = :id) THEN MAX(sorteringsordning - 1, 1) "
           "ELSE sorteringsordning "
           "END"
           )
    params = {
        'id': _id,
    }
    run_query(db=db, sql=sql, params=params)