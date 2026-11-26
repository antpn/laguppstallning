from dataclasses import dataclass


@dataclass(frozen=True)
class Migration:
    up: str                        # filnamn i scripts/
    description: str = ""          # läsbar rad för människor


MIGRATIONS: dict[int, Migration] = {
    1: Migration("001_initial_schema.sql", "First version of all tables"),
    2: Migration("002_cascade_fk_in_platser_kassun.sql", "Cascade on fk in platser_kassun"),
    3: Migration("003_introduce_position_type.sql", "Introduce position type"),
}

TARGET_VERSION = max(MIGRATIONS)   # programmets schemaversion = högsta nyckeln