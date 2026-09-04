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