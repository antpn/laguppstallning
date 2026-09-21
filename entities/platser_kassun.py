from dataclasses import dataclass

from entities.entities import Entity


@dataclass
class WeaponPlaces(Entity):
    id:int
    omr:int
    placering:int
