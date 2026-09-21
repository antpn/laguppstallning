from datetime import date
from typing import List

from database.connection import Database
from database.utils import get_query
from entities.kassunlista import VpnPositionsInCombobox, KassunlistaView


def select_kassunlista_view(db: Database) -> List[KassunlistaView]:
    sql = "SELECT * FROM kassunlista_view"
    res = get_query(db=db, sql=sql)
    return [KassunlistaView(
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