from dataclasses import dataclass

from entities.entities import Entity


@dataclass
class Subunits(Entity):
    id: int
    enhet: str
    sorteringsordning: int