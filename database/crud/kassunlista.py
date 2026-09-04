from typing import List

from database.connection import Database
from database.utils import get_query
from entities.kassunlista import VpnPositionsInCombobox

def get_position_list(db:Database) -> List[VpnPositionsInCombobox]:
    sql = ("SELECT omrade || ' ' || placering, platser_kassun.id "
           "FROM platser_kassun "
           "LEFT JOIN omr_kassun ON omr_kassun.id = platser_kassun.omr "
           "ORDER BY omr, placering")
    res = get_query(db=db, sql=sql)
    return [VpnPositionsInCombobox(id=int(r[1]), position=str(r[0])) for r in res]