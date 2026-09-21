from dataclasses import dataclass

from entities.entities import Entity


@dataclass
class AreaWeapons(Entity):
    id: int
    omrade: str
    sorteringsordning: int