from dataclasses import dataclass

from entities.entities import Entity

@dataclass
class GradesTable(Entity):
    """
    Referencing "grader" in DB
    """
    id: int
    forkortning: str
    grad: str
    sorteringsordning: int | None


@dataclass
class GradesInComboBox(Entity):
    """
    Referencing "grader" in DB
    """
    id: int
    grad: str