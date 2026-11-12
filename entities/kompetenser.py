from dataclasses import dataclass

from entities.entities import Entity


@dataclass
class PersonalKompetens(Entity):
    personal_id: int
    kompetens_id: int | None = None
    year: str | None = None
    giltig: str | None = None
    kommentar: str | None = None

@dataclass
class PersonalKompetenserView(PersonalKompetens):
    kompetens:str | None = None


@dataclass
class Kompetens(Entity):
    id: int
    kompetens: str

