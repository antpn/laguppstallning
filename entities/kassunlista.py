from dataclasses import dataclass

from entities.entities import Entity

@dataclass
class VpnPositionsInCombobox(Entity):
    id: int
    position: str