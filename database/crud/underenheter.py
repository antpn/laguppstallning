from database.connection import Database
from database.utils import get_query, run_query

from entities.underenheter import Subunits
from gui.views.utils import NewPositions


def select_all(db: Database) -> list[Subunits]:
    sql = "SELECT * FROM underenheter ORDER BY sorteringsordning"
    res = get_query(db=db, sql=sql)
    return [Subunits(**r) for r in res]


def insert_enhet(db: Database, new_unit:str) -> int:
    sql = ("INSERT INTO underenheter (enhet, sorteringsordning) "
           "VALUES (?, COALESCE((SELECT MAX(sorteringsordning) + 1 FROM underenheter), 1))")
    new_id = run_query(db, sql, (new_unit, ))
    return new_id


def update_enhet_name(db: Database, _id:int, new_unit:str):
    sql = "UPDATE underenheter SET enhet=? WHERE id=?"
    run_query(db, sql, (new_unit, _id))


def delete_unit(db: Database, _id:int):
    """
    Delete a unit from the table underenheter
    :param db: A database connection
    :param _id: The id of the unit in the database
    :return: None
    """
    # We need to update the sort order for all units with a higher value than the one that is being removed.
    sql_update_srt = ('UPDATE underenheter '
                      'SET sorteringsordning = sorteringsordning - 1 '
                      'WHERE '
                      'sorteringsordning > (SELECT sorteringsordning FROM underenheter WHERE id = ?)')
    sql = "DELETE FROM underenheter WHERE id=?"
    run_query(db, sql_update_srt, (_id, ))
    run_query(db, sql, (_id,))


def update_sort_order(db: Database, new_positions: list[NewPositions]):
    """
    Update the sort order ot the table underenheter
    :param db: A database connection
    :param new_positions: A list of new positions together with their sort order
    :return: None
    """

    sql = "UPDATE underenheter SET sorteringsordning=? WHERE id=?"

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