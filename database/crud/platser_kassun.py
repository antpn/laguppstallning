from database.connection import Database
from database.utils import get_query, run_query
from entities.platser_kassun import WeaponPlaces
from gui.views.utils import OrderedItem


def select_positions_in_area(db: Database, unit_id: int) -> list[OrderedItem]:
    sql = ("SELECT id AS id, placering AS item "
           "FROM platser_kassun "
           "WHERE omr = ? "
           "ORDER BY placering")

    res = get_query(db=db, sql=sql, params=(unit_id,))

    return [OrderedItem(id=int(r[0]), item=str(r[1])) for r in res]


def insert_position(db: Database, new_position:str, area_id: int) -> int:
    sql = "INSERT INTO platser_kassun (omr, placering) VALUES (?, ?)"
    params = (area_id, new_position)

    return run_query(db=db, sql=sql, params=params)

def update_position(db: Database, position_id:int, new_name:str):
    sql = "UPDATE platser_kassun SET placering = ? WHERE id = ?"
    params = (new_name, position_id)

    run_query(db=db, sql=sql, params=params)

def delete_position(db: Database, position_id:int):
    sql = "DELETE FROM platser_kassun WHERE id = ?"
    params = (position_id,)

    run_query(db=db, sql=sql, params=params)


def select_position(db:Database, position_id:int) -> WeaponPlaces | None:
    sql = "SELECT * FROM platser_kassun WHERE id = ?"
    res = get_query(db=db, sql=sql, params=(position_id,))

    if len(res) == 0:
        return None
    else:
        return WeaponPlaces(**res[0])