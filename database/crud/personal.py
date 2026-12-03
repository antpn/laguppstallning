from dataclasses import asdict
from datetime import date

from database.connection import Database
from database.crud import personal_kommentar, personal_kompetens
from database.utils import run_query, generate_insert, generate_update, get_query, parse_filter_with_none
from entities.person import Person, PersonInCombobox, PersonalWeapons, PersonalListPDF, PersonForPdf, PersonTable

PERSON_QUERY = """ 
    SELECT 
        p.*, 
        bp.id AS befattning_plut_id,
        u.enhet AS enhet,
        b.befattning AS befattning_plut_name,
		prio_b.befattnings_id AS befattnings_id_prio,
        prio_b.befattning AS befattning_prio_name,
        g.grad AS grad_name,
        kp.placering AS vpn_placering_number,
		ok.omrade AS vpn_omrade
    FROM personal AS p
    LEFT JOIN plutonsbefattningar_personal AS bp ON bp.personal_id = p.id
    LEFT JOIN underenheter AS u ON u.id = bp.enhet
    LEFT JOIN plutonsbefattningar AS b ON b.id = bp.befattning_id
    LEFT JOIN grader AS g ON p.grad = g.id
	LEFT JOIN platser_kassun AS kp ON kp.id = p.vpn_placering
	LEFT JOIN omr_kassun AS ok ON ok.id = kp.omr
	LEFT JOIN priobefattningar AS prio_b ON prio_b.id = p.befattning_prio
"""

def get_person(db: Database, person_id: int) -> Person:
    sql = PERSON_QUERY + " \n WHERE p.id = ?"

    res = get_query(db=db, sql=sql, params=(person_id,))
    return Person(**res[0])

def select_persons(db: Database, subunits_filter: list[int | None] = [],
                          extra_filter: str | None = None, order_by: str = None) -> list[Person]:
    where_str, params = parse_filter_with_none('u.id', subunits_filter, extra_filter)

    if order_by is None:
        order_by = " \n ORDER BY u.sorteringsordning NULLS LAST, bp.sorteringsordning NULLS LAST"
    else:
        order_by = f' \n ORDER BY {order_by}'

    sql = PERSON_QUERY + where_str + order_by

    res = get_query(db, sql, params)

    return [Person(**r) for r in res]

def insert(db: Database, person: PersonTable):
    sql, values = generate_insert(person, 'personal')
    return run_query(db, sql, values)


def update(db: Database, person: PersonTable):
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


def select_persons_in_prio_position(db: Database, prio_id: int) -> list[PersonInCombobox]:
    """
    Get a list of all personal that have a specific prio position.
    :param db: A database connection
    :param prio_id: The id of the prio position
    :return: A list of PersonInCombobox for personal thar specific prio position
    """
    sql = "SELECT id, efternamn || ' ' || fornamn AS name FROM personal WHERE befattning_prio= ?"
    res = get_query(db, sql, (prio_id,))

    return [PersonInCombobox(**r) for r in res]


def select_personal_not_in_prio_position(db: Database, prio_id: int) -> list[PersonInCombobox]:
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


def update_prio_position(db: Database, person_id: int, prio_id: int | None):
    sql = "UPDATE personal SET befattning_prio = ? WHERE id = ?"
    run_query(db, sql, (prio_id, person_id))


def clear_prio_position(db: Database, prio_id: int):
    sql = "UPDATE personal SET befattning_prio = NULL WHERE befattning_prio = ?"
    run_query(db, sql, (prio_id,))


def get_weapon_for_person(db: Database, person_id: int) -> PersonalWeapons:
    sql = ("SELECT id, vpn_placering, vpn_nr, vpn_rodpunkt, vpn_las, ksp_grg, vpn_kommentar, vpn_inventerat "
           "FROM personal WHERE id = ?")
    res = dict(get_query(db, sql, (person_id,))[0])
    res['vpn_inventerat'] = date.fromisoformat(res['vpn_inventerat']) if res['vpn_inventerat'] else None
    return PersonalWeapons(**res)


def select_person_in_weapons_position(db: Database, weapons_position_id: int) -> int | None:
    sql = "SELECT id FROM personal WHERE vpn_placering = ?"
    res = get_query(db, sql, (weapons_position_id,))
    if len(res) == 0:
        return None
    else:
        return int(res[0][0])


def update_weapon_for_person(db: Database, weapons_data: PersonalWeapons):
    sql_clean = "UPDATE personal SET vpn_placering = NULL WHERE vpn_placering = :vpn_placering"
    sql_update = ("UPDATE personal SET "
                  "vpn_placering = :vpn_placering, "
                  "vpn_nr = :vpn_nr, "
                  "vpn_rodpunkt = :vpn_rodpunkt, "
                  "vpn_las = :vpn_las, "
                  "ksp_grg = :ksp_grg, "
                  "vpn_kommentar = :vpn_kommentar, "
                  "vpn_inventerat = :vpn_inventerat "
                  "WHERE id = :id")

    params = asdict(weapons_data)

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


def get_personnel_for_pdf(db: Database, subunits_filter: list[int | None] = [],
                          extra_filter: str | None = None, order_by: str = None) -> list[PersonalListPDF]:
    where_str, params = parse_filter_with_none('e.id', subunits_filter, extra_filter)

    order_by = '' if order_by is None else f'ORDER BY {order_by}'

    sql = f"""
    SELECT
	e.enhet,
	b.befattning, 
	efternamn || ' ' || fornamn AS namn, 
	tel1,
	epost,
	adress,
	tel2,
	arbete, 
	fodelsedatum,
	g.grad,
	grad_sedan,
	ppb.befattnings_id, 
	ppb.befattning AS prio_befattning,
	i_befattning_sedan,
	vpn_nr,
	vpn_rodpunkt,
	vpn_las,
	ksp_grg,
	vpn_kommentar,
	vpn_inventerat
    FROM personal AS p
    LEFT JOIN plutonsbefattningar_personal AS pb ON p.id = pb.personal_id
    LEFT JOIN plutonsbefattningar AS b ON b.id = pb.befattning_id
    LEFT JOIN underenheter AS e ON e.id =  pb.enhet
	LEFT JOIN grader AS g ON g.id = p.grad
	FULL JOIN priobefattningar AS ppb ON ppb.id = p.befattning_prio
    {where_str}
    {order_by}
    """
    res = get_query(db, sql, params)

    return [PersonalListPDF(**r) for r in res]


def get_person_for_pdf(db: Database, person_id: int) -> PersonForPdf:
    person_data = get_person(db, person_id)
    comments = personal_kommentar.select_person(db, person_id)
    competency = personal_kompetens.select_person(db, person_id)

    return PersonForPdf(**asdict(person_data),kompetenser=competency, kommentarer=comments)
