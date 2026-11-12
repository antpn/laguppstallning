from dataclasses import dataclass
from datetime import datetime

from entities.entities import Entity

@dataclass
class PersonalKommentar(Entity):
    """Referencing personal_kommentar"""
    personal_id: int
    kommentar: str | None = None
    id: int | None = None
    datum: datetime | None = None
