from database.connection import Database
from database.crud import underenheter, plutonsbefattning_type
from database.utils import get_query, run_query, parse_filter_with_none
from entities.misc import Pivot
from entities.person import PersonalListPDF
from entities.plutonsbefattningar import PlutonsBefattningarPersonal, PositionsAndId
from gui.views.utils import NewPositions, OrderedItem


def select_personal_befattningar_view(db: Database) -> list[PlutonsBefattningarPersonal]:
    sql = """
    SELECT 
        pl_bef.id,
        pl_bef.enhet AS 'enhet_id',
        underenheter.enhet AS 'enhet',
        pl_bef.befattning_id,
        bef.befattning AS 'befattning',
        pl_bef.personal_id,
        p.efternamn || ' ' || p.fornamn AS 'namn',
        pl_bef.sorteringsordning
    FROM plutonsbefattningar_personal AS pl_bef
    LEFT JOIN underenheter ON underenheter.id = pl_bef.enhet
    LEFT JOIN plutonsbefattningar AS bef ON bef.id = pl_bef.befattning_id
    FULL JOIN personal AS p ON p.id = pl_bef.personal_id
    LEFT JOIN priobefattningar AS prio ON prio.id = p.befattning_prio
    WHERE pl_bef.id IS NOT NULL
    ORDER BY underenheter.sorteringsordning NULLS LAST, pl_bef.sorteringsordning NULLS LAST
    """
    res = get_query(db=db, sql=sql)

    return [PlutonsBefattningarPersonal(**dict(r)) for r in res]


def select_positions_in_unit(db: Database, unit_id: int) -> list[PositionsAndId]:
    sql = ("SELECT pb.id, b.befattning "
           "FROM plutonsbefattningar_personal AS pb "
           "LEFT JOIN plutonsbefattningar AS b ON pb.befattning_id = b.id "
           "WHERE enhet = ? "
           "ORDER BY sorteringsordning")

    res = get_query(db=db, sql=sql, params=(unit_id,))

    return [PositionsAndId(**dict(r)) for r in res]


def update_sort_order(db: Database, new_positions: list[NewPositions]):
    """
    Update the sort order ot the table plutonsbefattningar_personal
    :param db: A database connection
    :param new_positions: A list of new positions together with their sort order
    :return: None
    """

    sql = "UPDATE plutonsbefattningar_personal SET sorteringsordning=? WHERE id=?"

    conn = db.connect()
    try:
        for _id, position in new_positions:
            conn.execute(sql, (position, _id))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def insert_position_to_unit(db: Database, position_id: int, unit_id: int) -> int:
    """
    Update the plutonsbefattningar_personal table with a new position for a specific unit.
    The position will get the last place in sorteringsordning.
    :param db: A database connection
    :param position_id: The id of the new position to add
    :param unit_id: The id of the unit for the position.
    :return: The id of the new position
    """

    sql = ("INSERT INTO plutonsbefattningar_personal (enhet, befattning_id, sorteringsordning) "
           "VALUES ("
           ":unit, :position,"
           "COALESCE((SELECT MAX(sorteringsordning) + 1 FROM plutonsbefattningar_personal WHERE enhet = :unit), 1))"
           )
    params = {"unit": unit_id, "position": position_id}

    new_id = run_query(db=db, sql=sql, params=params)

    return new_id


def remove_position_from_unit(db: Database, position_id: int) -> int:
    """
    Remove a position from plutonsbefattningar_personal table for a specific unit.
    :param db: A database connection
    :param position_id: The id of the new position to add
    :return: The id of the position in the plutonsbefattningar table
    """

    params = {"position_id": position_id}

    sql_pid = ('SELECT b.id FROM plutonsbefattningar AS b '
               'LEFT JOIN plutonsbefattningar_personal AS pb ON b.id = pb.befattning_id '
               'WHERE pb.id = :position_id')
    # We need to update the sort order for all positions with a higher value than the one that is being removed.
    sql_update_sort = ('UPDATE plutonsbefattningar_personal '
                       'SET sorteringsordning = sorteringsordning - 1 '
                       'WHERE '
                       'enhet = (SELECT enhet FROM plutonsbefattningar_personal WHERE id = :position_id) '
                       'AND '
                       'sorteringsordning > (SELECT sorteringsordning FROM plutonsbefattningar_personal WHERE id = :position_id)')
    sql_rm = 'DELETE FROM plutonsbefattningar_personal WHERE id = :position_id'

    conn = db.connect()
    try:
        cur = conn.execute(sql_pid, params)
        res = cur.fetchone()[0]
        conn.execute(sql_update_sort, params)
        conn.execute(sql_rm, params)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

    return res


def get_person_in_position(db: Database, position_id: int) -> int | None:
    """
    Get the person id for a position in the plutonsbefattningar_personal table.
    :param db: A database connection
    :param position_id: The id of the position to get.
    :return: The id of the person in the plutonsbefattningar table
    """
    sql = 'SELECT personal_id FROM plutonsbefattningar_personal WHERE id = ?'
    res = get_query(db=db, sql=sql, params=(position_id,))
    if len(res) > 0:
        person_id = res[0][0]
    else:
        person_id = None
    return person_id


def get_position_for_person(db: Database, person_id: int) -> PositionsAndId | None:
    """
    Get the position a certain person has.
    :param db: A database connection
    :param person_id: The id of the person to get the position for.
    :return: A PositionsAndId object or None if the person doesn't have a position.
    """
    sql = ('SELECT befattning_id, befattning '
           'FROM plutonsbefattningar_personal AS pb '
           'LEFT JOIN plutonsbefattningar AS b ON pb.befattning_id = b.id '
           'WHERE personal_id = ?')

    res = get_query(db=db, sql=sql, params=(person_id,))
    if len(res) > 0:
        position = PositionsAndId(id=res[0][0], befattning=res[0][1])
    else:
        position = None
    return position


def update_person_in_position(db: Database, person_id: int, befattning_id: int):
    sql_clean = 'UPDATE plutonsbefattningar_personal SET personal_id = NULL WHERE personal_id = :person_id'
    sql_update = 'UPDATE plutonsbefattningar_personal SET personal_id = :person_id WHERE id = :befattning_id'

    params = {'person_id': person_id, 'befattning_id': befattning_id}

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


def select_unit_position(db: Database) -> list[OrderedItem]:
    sql = """
        SELECT pb.id, u.enhet || ' - ' || b.befattning 
        FROM plutonsbefattningar_personal AS pb 
        LEFT JOIN plutonsbefattningar AS b ON pb.befattning_id = b.id
        LEFT JOIN underenheter AS u ON u.id = pb.enhet
        ORDER BY u.sorteringsordning, pb.sorteringsordning 
        """
    res = get_query(db=db, sql=sql)
    return [OrderedItem(item=r[1], id=r[0]) for r in res]


def get_summary(db: Database) -> Pivot:
    rows = underenheter.select_all(db)
    cols = plutonsbefattning_type.select_types(db)

    n_sql = """
        SELECT pb.enhet, b.type_id, COUNT(*)
        FROM plutonsbefattningar_personal AS pb
        LEFT JOIN plutonsbefattningar AS b ON b.id = pb.befattning_id
        WHERE pb.enhet IS NOT NULL AND b.type_id IS NOT NULL AND personal_id IS NOT NULL
        GROUP BY pb.enhet, b.type_id
    """

    n_res = get_query(db=db, sql=n_sql)

    n = {(r_id, c_id): n for r_id, c_id, n in n_res}

    return Pivot(
        rows=[r.enhet for r in rows],
        columns=[c.type for c in cols],
        values=[
            [n.get((r.id, c.id), 0) for c in cols]
            for r in rows
        ]
    )

def get_personnel_positions_for_pdf(db: Database, subunits_filter: list[int | None] = [],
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
    FROM plutonsbefattningar_personal AS pb
    FULL JOIN personal AS p ON p.id = pb.personal_id
    LEFT JOIN plutonsbefattningar AS b ON b.id = pb.befattning_id
    LEFT JOIN underenheter AS e ON e.id =  pb.enhet
	LEFT JOIN grader AS g ON g.id = p.grad
	LEFT JOIN priobefattningar AS ppb ON ppb.id = p.befattning_prio
    {where_str}
    {order_by}
    """
    res = get_query(db, sql, params)

    return [PersonalListPDF(**r) for r in res]