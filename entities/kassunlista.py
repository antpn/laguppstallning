from dataclasses import dataclass
from datetime import datetime

from entities.entities import Entity

@dataclass
class VpnPositionsInCombobox(Entity):
    id: int
    position: str

@dataclass
class KassunlistaPersonal(Entity):
    """
    Referencing "omr_kassun", "platser_kassun" and "personal" in DB
    """
    id: int
    omrade: str
    placering: int
    namn: str | None = None
    vpn_nr: str | None = None
    vpn_rodpunkt: str | None = None
    vpn_las: str | None = None
    ksp_grg: str | None = None
    vpn_kommentar: str | None = None
    vpn_inventerat: datetime | None = None