from dataclasses import dataclass

from entities.entities import Entity


@dataclass
class GradesInComboBox(Entity):
    id: int
    grad: str