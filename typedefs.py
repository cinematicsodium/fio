from pathlib import Path
from typing import Annotated, TypeAlias

from pydantic import StringConstraints


UpperStr = Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True)]
LowerStr = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True)]

AbsolutePath: TypeAlias = Path
PathLike: TypeAlias = str | Path

ScalarType: TypeAlias = bool | float | str | int | None
SCALAR = (bool, float, str, int, type(None))

Number: TypeAlias = int | float
MaxCount: TypeAlias = int
NumberGroup: TypeAlias = tuple[Number, ...]
Combination: TypeAlias = NumberGroup
NumberGroups: TypeAlias = list[NumberGroup]
OccurrenceLimits: TypeAlias = dict[Number, MaxCount]
NUMERIC = (int, float)
