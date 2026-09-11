from database.connection import Database
from database.utils import run_query, generate_insert, generate_update, get_query
from entities.person import Person, PersonInCombobox


def get_person(db: Database, person_id: int) -> Person:
    sql = "SELECT * FROM personal WHERE id = ?"
    res = get_query(db=db, sql=sql, params=(person_id,))
    return Person(**res[0])

def insert(db: Database, person: Person):
    sql, values = generate_insert(person, 'personal')
    return run_query(db, sql, values)

def update(db: Database, person: Person):
    sql, values = generate_update(person, 'personal')
    return run_query(db, sql, values)

def delete(db: Database, person_id: int):
    sql = "DELETE FROM personal WHERE id = ?"
    return run_query(db, sql, params=(person_id,))


def get_personal_list(db: Database) -> list[PersonInCombobox]:
    """
    Get a list of all personal and their id's, suitable for inserting into a Combobox
    :param db: A database connection
    :return: A list of PersonInCombobox
    """
    sql = "SELECT id, efternamn || ' ' || fornamn AS name FROM personal ORDER BY efternamn, fornamn"
    res = get_query(db, sql)

    return [PersonInCombobox(**r) for r in res]


def select_persons_in_prio_position(db: Database, prio_id:int) -> list[PersonInCombobox]:
    """
    Get a list of all personal that have a specific prio position.
    :param db: A database connection
    :param prio_id: The id of the prio position
    :return: A list of PersonInCombobox for personal thar specific prio position
    """
    sql = "SELECT id, efternamn || ' ' || fornamn AS name FROM personal WHERE befattning_prio= ?"
    res = get_query(db, sql, (prio_id,))

    return [PersonInCombobox(**r) for r in res]


def select_personal_not_in_prio_position(db: Database, prio_id:int):
    """
    Get a list of all personal that not have a specific prio position.
    :param db: A database connection
    :param prio_id: The id of the prio position
    :return: A list of PersonInCombobox for personal that are not in that specific prio position
    """
    sql = ("SELECT id, efternamn || ' ' || fornamn AS name FROM personal "
           "WHERE NOT befattning_prio= ? OR befattning_prio IS NULL")
    res = get_query(db, sql, (prio_id,))

    return [PersonInCombobox(**r) for r in res]


def update_prio_position(db:Database, person_id:int, prio_id:int | None):
    sql = "UPDATE personal SET befattning_prio = ? WHERE id = ?"
    run_query(db, sql, (prio_id, person_id))


def clear_prio_position(db:Database, prio_id:int):
    sql = "UPDATE personal SET befattning_prio = NULL WHERE befattning_prio = ?"
    run_query(db, sql, (prio_id, ))