from dataclasses import dataclass

from entities.entities import Entity

@dataclass
class Priobefattningar(Entity):
    id:int
    befattnings_id: int
    befattning: str
    flera_ok: int

@dataclass
class PositionsInComboBox(Entity):
    id: int
    position: str

@dataclass
class PriobefattningarPersonal(Entity):
    id: int
    befattnings_id: int
    prio_befattning: str
    fodelsedatum: str | None
    namn: str | None
    i_befattning_sedan: int | None
    plut_befattning: str | None
