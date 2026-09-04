from database.connection import Database
from database.utils import get_query
from entities.person import PersonalShortView


def select_all(db: Database) -> list[PersonalShortView]:
    sql = "SELECT * FROM personal_short_view"
    res = get_query(db=db, sql=sql)

    return [PersonalShortView(**dict(r)) for r in res]