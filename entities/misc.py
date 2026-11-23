from dataclasses import dataclass
from functools import cached_property


@dataclass(frozen=True)
class Pivot:
    """Number of rows in a main table over (rows, columns). values[rows][columns]."""
    rows: list[str]
    columns: list[str]
    values: list[list[int]]

    @cached_property
    def row_sum(self) -> list[int]:
        return [sum(row) for row in self.values]

    @cached_property
    def col_sum(self) -> list[int]:
        return [sum(row[k] for row in self.values) for k in range(len(self.columns))]

    @cached_property
    def total_sum(self) -> int:
        return sum(self.row_sum)
