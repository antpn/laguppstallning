from datetime import date
from typing import List

from database.connection import Database
from database.utils import get_query, run_query
from entities.kassunlista import KassunlistaPersonal, VpnPositionsInCombobox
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


def select_kassunlista_view(db: Database) -> List[KassunlistaPersonal]:
    sql = """
    SELECT 
        plats.id AS id,
        o.omrade AS omrade, 
        plats.placering, 
        efternamn || ' ' || fornamn AS namn, 
        vpn_nr, 
        vpn_rodpunkt, 
        vpn_las, 
        ksp_grg, 
        vpn_kommentar, 
        vpn_inventerat
    FROM platser_kassun AS plats
    LEFT JOIN omr_kassun AS o ON plats.omr = o.id
    LEFT JOIN personal AS p ON plats.id = p.vpn_placering
    """

    res = get_query(db=db, sql=sql)
    return [KassunlistaPersonal(
        id=r[0],
        omrade=r[1],
        placering=r[2],
        namn=r[3],
        vpn_nr=r[4],
        vpn_rodpunkt=r[5],
        vpn_las=r[6],
        ksp_grg=r[7],
        vpn_kommentar=r[8],
        vpn_inventerat=date.fromisoformat(r[9]) if r[9] is not None else None
    ) for r in res]


def get_position_list(db:Database) -> List[VpnPositionsInCombobox]:
    sql = ("SELECT omrade || ' ' || placering, platser_kassun.id "
           "FROM platser_kassun "
           "LEFT JOIN omr_kassun ON omr_kassun.id = platser_kassun.omr "
           "ORDER BY omr, placering")
    res = get_query(db=db, sql=sql)
    return [VpnPositionsInCombobox(id=int(r[1]), position=str(r[0])) for r in res]
