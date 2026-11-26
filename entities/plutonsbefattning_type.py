from dataclasses import dataclass

from entities.entities import Entity


@dataclass
class PlatoonPositionType(Entity):
    id: int
    type: str
    sorteringsordning: int