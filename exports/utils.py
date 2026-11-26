from dataclasses import dataclass


@dataclass(frozen=True)
class ColumnSpec:
    field: str | list[str]
    header: str
    width: float
    truncate: bool = True
    separator = ' '