from typing import List

from database.connection import Database
from database.utils import get_query, run_query
from entities.grader import GradesInComboBox, GradesTable


def select_all(db:Database)->List[GradesTable]:
    sql = "SELECT * FROM grader order by sorteringsordning"
    res = get_query(db=db, sql=sql)
    return [GradesTable(**r) for r in res]

def select_grade(db:Database, grade_id:int)->GradesTable:
    sql = "SELECT * FROM grader WHERE id = ?"
    res = get_query(db=db, sql=sql, params=(grade_id,))
    return GradesTable(**res[0])

def get_select_list(db:Database)->List[GradesInComboBox]:
    sql = "SELECT id, grad FROM grader"
    res = get_query(db=db, sql=sql)
    return [GradesInComboBox(id=int(r[0]), grad=str(r[1])) for r in res]


def insert_grade(db:Database, data: GradesTable) -> int:
    sql = ("INSERT INTO grader (forkortning, grad, sorteringsordning) "
           "VALUES (:forkortning, :grad, COALESCE((SELECT MAX(sorteringsordning) + 1 FROM grader), 1))")
    params = {
        'forkortning': data.forkortning,
        'grad': data.grad}
    new_id = run_query(db, sql, params)
    return new_id

def update_grade(db:Database, data: GradesTable) -> None:
    sql = ("UPDATE grader "
           "SET forkortning = :forkortning, grad = :grad, sorteringsordning = :sorteringsordning "
           "WHERE id= :id")
    params = {
        'id': data.id,
        'forkortning': data.forkortning,
        'grad': data.grad,
        'sorteringsordning': data.sorteringsordning
    }
    run_query(db, sql, params)


def delete_grade(db:Database, grade_id:int) -> None:
    sql = ("UPDATE grader SET sorteringsordning = sorteringsordning - 1 "
           "WHERE sorteringsordning > (SELECT sorteringsordning FROM grader WHERE id = ?)")
    run_query(db=db, sql=sql, params=(grade_id,))
    sql = "DELETE FROM grader WHERE id = ?"
    run_query(db=db, sql=sql, params=(grade_id,))



def move_grade_up(db:Database, grade_id:int) -> None:
    sql = ("UPDATE grader SET sorteringsordning = CASE "
           "WHEN id = :id THEN MAX(sorteringsordning - 1, 1) "
           "WHEN sorteringsordning = (SELECT sorteringsordning - 1 FROM grader WHERE id = :id) THEN MIN(sorteringsordning + 1, (SELECT COUNT(id) FROM grader)) "
           "ELSE sorteringsordning "
           "END"
           )
    params = {
        'id' : grade_id,
    }
    run_query(db=db, sql=sql, params=params)

def move_grade_down(db:Database, grade_id:int) -> None:
    sql = ("UPDATE grader SET sorteringsordning = CASE "
           "WHEN id = :id THEN MIN(sorteringsordning + 1, (SELECT COUNT(id) FROM grader)) "
           "WHEN sorteringsordning = (SELECT sorteringsordning + 1 FROM grader WHERE id = :id) THEN MAX(sorteringsordning - 1, 1) "
           "ELSE sorteringsordning "
           "END"
           )
    params = {
        'id': grade_id,
    }
    run_query(db=db, sql=sql, params=params)