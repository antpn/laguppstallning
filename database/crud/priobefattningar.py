from typing import List

from database.connection import Database
from database.utils import get_query
from entities.priobefattningar import PositionsInComboBox, Priobefattningar


def select_priobefattningar(db: Database) -> List[Priobefattningar]:
    """
    Select all from the table priobefattningar
    :param db: A database object
    :return: A list of Priobefattningar
    """
    sql = 'SELECT * FROM priobefattningar ORDER BY befattnings_id'
    res = get_query(db=db, sql=sql)
    return [Priobefattningar(**r) for r in res]

def select_priobefattning(db: Database, position_id:int) -> Priobefattningar | None:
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


def get_select_list(db:Database) -> List[PositionsInComboBox]:
    sql = "SELECT befattnings_id || ' ' || befattning, id FROM priobefattningar ORDER BY befattnings_id"
    res = get_query(db=db, sql=sql)
    return [PositionsInComboBox(id=int(r[1]), position=str(r[0])) for r in res]