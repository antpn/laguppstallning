from dataclasses import dataclass

from entities.entities import Entity

@dataclass
class Plutonsbefattningar(Entity):
    id: int
    befattning: str
    type_id: int | None

@dataclass
class PlutonsBefattningarPersonal(Entity):
    id: int
    enhet_id: int
    enhet: str
    befattning_id: int
    befattning: str
    personal_id: int | None
    namn: str | None
    sorteringsordning: int

@dataclass
class PositionsAndId(Entity):
    id: int
    befattning: int


