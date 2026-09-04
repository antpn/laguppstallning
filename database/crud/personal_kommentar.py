from datetime import datetime
from typing import List

from database.connection import Database
from database.utils import get_query, run_query
from entities.kommentar import PersonalKommentar


def select_person(db:Database, personal_id:int) -> List[PersonalKommentar]:
    sql = 'SELECT * FROM personal_kommentar WHERE personal_id = ? ORDER BY datum DESC'
    res = get_query(db=db, sql=sql, params=(personal_id,))
    if len(res) == 0:
        return []
    else:
        return [
            PersonalKommentar(
                id=int(r[0]),
                personal_id=int(r[1]),
                datum=datetime.fromisoformat(r[2]),
                kommentar=r[3]
            ) for r in res]


def insert_comment(db:Database, comment: PersonalKommentar):
    sql = "INSERT INTO personal_kommentar (personal_id, kommentar) VALUES (:personal_id, :kommentar)"
    params = {"personal_id": comment.personal_id, "kommentar": comment.kommentar}
    run_query(db=db, sql=sql, params=params)

def update_comment(db:Database, comment: PersonalKommentar):
    sql = ("UPDATE personal_kommentar SET kommentar = :kommentar "
           "WHERE id = :id")
    params = {"kommentar": comment.kommentar, "id": comment.id}
    run_query(db=db, sql=sql, params=params)

def delete_comment(db:Database, comment: PersonalKommentar):
    sql = "DELETE FROM personal_kommentar WHERE id = :id"
    params = {"id": comment.id}
    run_query(db=db, sql=sql, params=params)