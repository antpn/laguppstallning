from typing import List

from database.connection import Database
from database.utils import get_query
from entities.grader import GradesInComboBox


def get_select_list(db:Database)->List[GradesInComboBox]:
    sql = "SELECT id, grad FROM grader"
    res = get_query(db=db, sql=sql)
    return [GradesInComboBox(id=int(r[0]), grad=str(r[1])) for r in res]
