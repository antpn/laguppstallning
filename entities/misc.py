from dataclasses import dataclass

from entities.entities import Entity


@dataclass
class Summary(Entity):
    enhet: str
    antal: int
    n_pc: int
    n_sig: int
    n_dog: int
    n_gc: int
    n_sold: int
    n_med: int
    n_driv: int
