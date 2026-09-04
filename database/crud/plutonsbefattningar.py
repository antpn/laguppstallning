from database.connection import Database
from database.utils import get_query, run_query
from entities.plutonsbefattningar import PersonalBefattningarView, PositionsAndId
from gui.views.utils import NewPositions


def select_personal_befattningar_view(db: Database) -> list[PersonalBefattningarView]:
    sql = "SELECT * FROM personal_befattningar_view"
    res = get_query(db=db, sql=sql)

    return [PersonalBefattningarView(**dict(r)) for r in res]


def select_positions_in_unit(db: Database, unit_id: int) -> list[PositionsAndId]:
    sql = ("SELECT pb.id, b.befattning "
           "FROM plutonsbefattningar_personal AS pb "
           "LEFT JOIN plutonsbefattningar AS b ON pb.befattning_id = b.id "
           "WHERE enhet = ? "
           "ORDER BY sorteringsordning")

    res = get_query(db=db, sql=sql, params=(unit_id,))

    return [PositionsAndId(**dict(r)) for r in res]


def delete_position(db: Database, position_id: int):
    sql = "DELETE FROM personal_befattningar WHERE position_id = ?"

    run_query(db, sql, (position_id,))


def update_sort_order(db: Database, new_positions: list[NewPositions]):
    """
    Update the sort order ot the table plutonsbefattningar_personal
    :param db: A database connection
    :param new_positions: A list of new positions together with their sort order
    :return: None
    """

    sql = "UPDATE plutonsbefattningar_personal SET sorteringsordning=? WHERE id=?"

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


def select_available_positions(db: Database) -> list[PositionsAndId]:
    sql = "SELECT * FROM plutonsbefattningar ORDER BY befattning"
    res = get_query(db=db, sql=sql)

    return [PositionsAndId(**dict(r)) for r in res]


def insert_position_to_unit(db: Database, position_id: int, unit_id: int) -> int:
    """
    Update the plutonsbefattningar_personal table with a new position for a specific unit.
    The position will get the last place in sorteringsordning.
    :param db: A database connection
    :param position_id: The id of the new position to add
    :param unit_id: The id of the unit for the position.
    :return: The id of the new position
    """

    sql = ("INSERT INTO plutonsbefattningar_personal (enhet, befattning_id, sorteringsordning) "
           "VALUES ("
           ":unit, :position,"
           "(SELECT MAX(sorteringsordning) + 1 FROM plutonsbefattningar_personal WHERE enhet = :unit))"
           )
    params = {"unit": unit_id, "position": position_id}

    new_id = run_query(db=db, sql=sql, params=params)

    return new_id


def remove_position_from_unit(db: Database, position_id: int) -> int:
    """
    Remove a position from plutonsbefattningar_personal table for a specific unit.
    :param db: A database connection
    :param position_id: The id of the new position to add
    :return: The id of the position in the plutonsbefattningar table
    """

    params = {"position_id": position_id}

    sql_pid = ('SELECT b.id FROM plutonsbefattningar AS b '
               'LEFT JOIN plutonsbefattningar_personal AS pb ON b.id = pb.befattning_id '
               'WHERE pb.id = :position_id')
    # We need to update the sort order for all positions with a higher value than the one that is being removed.
    sql_update_sort = ('UPDATE plutonsbefattningar_personal '
                       'SET sorteringsordning = sorteringsordning - 1 '
                       'WHERE '
                       'enhet = (SELECT enhet FROM plutonsbefattningar_personal WHERE id = :position_id) '
                       'AND '
                       'sorteringsordning > (SELECT sorteringsordning FROM plutonsbefattningar_personal WHERE id = :position_id)')
    sql_rm = 'DELETE FROM plutonsbefattningar_personal WHERE id = :position_id'

    conn = db.connect()
    try:
        cur = conn.execute(sql_pid, params)
        res = cur.fetchone()[0]
        conn.execute(sql_update_sort, params)
        conn.execute(sql_rm, params)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

    return res


def insert_position(db: Database, position: str) -> int:
    """
    Insert a new position in the plutonsbefattningar table.
    :param db: A database connection
    :param position: The new position to add
    :return: The id of the position in the plutonsbefattningar table
    """

    sql = 'INSERT INTO plutonsbefattningar (befattning) VALUES (?)'
    params = (position,)
    new_id = run_query(db=db, sql=sql, params=params)

    return new_id

def update_position(db: Database, position_id: int, position: str):
    """
    Update a position in the plutonsbefattningar table.
    :param db: A database connection
    :param position_id: The id of the position to update
    :param position: The new position name
    :return: None
    """
    sql = 'UPDATE plutonsbefattningar SET befattning = ? WHERE id = ?'
    params = (position, position_id)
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


def get_person_in_position(db: Database, position_id: int) -> int | None:
    """
    Get the person id for a position in the plutonsbefattningar_personal table.
    :param db: A database connection
    :param position_id: The id of the position to get.
    :return: The id of the person in the plutonsbefattningar table
    """
    sql = 'SELECT personal_id FROM plutonsbefattningar_personal WHERE id = ?'
    res = get_query(db=db, sql=sql, params=(position_id,))
    if len(res) > 0:
        person_id = res[0][0]
    else:
        person_id = None
    return person_id


def get_position_for_person(db: Database, person_id: int) -> PositionsAndId | None:
    """
    Get the position a certain person has.
    :param db: A database connection
    :param person_id: The id of the person to get the position for.
    :return: A PositionsAndId object or None if the person doesn't have a position.
    """
    sql = ('SELECT befattning_id, befattning '
           'FROM plutonsbefattningar_personal AS pb '
           'LEFT JOIN plutonsbefattningar AS b ON pb.befattning_id = b.id '
           'WHERE personal_id = ?')

    res = get_query(db=db, sql=sql, params=(person_id,))
    if len(res) > 0:
        position = PositionsAndId(id = res[0][0], befattning = res[0][1])
    else:
        position = None
    return position

def update_person_in_position(db: Database, person_id: int, befattning_id: int):
    sql_clean = 'UPDATE plutonsbefattningar_personal SET personal_id = NULL WHERE personal_id = :person_id'
    sql_update = 'UPDATE plutonsbefattningar_personal SET personal_id = :person_id WHERE id = :befattning_id'

    params = {'person_id': person_id, 'befattning_id': befattning_id}

    conn = db.connect()
    try:

        conn.execute(sql_clean, params)
        conn.execute(sql_update, params)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()