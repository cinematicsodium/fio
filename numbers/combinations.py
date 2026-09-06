"""Generate and select target-sum number combinations."""

import random
from collections import Counter
from collections.abc import Iterable
from itertools import combinations
from math import comb
from numbers import Real
from typing import TypeAlias

from ..models import BaseModel

MaxCount: TypeAlias = int
NumberType: TypeAlias = int | float
NumberGroup: TypeAlias = tuple[NumberType, ...]
Combination: TypeAlias = NumberGroup
NumberGroups: TypeAlias = list[NumberGroup]
OccurrenceLimits: TypeAlias = dict[NumberType, MaxCount]
MAX_VALUES_LEN = 30
MAX_COMBINATIONS = 1_000_000


class GroupCombinations(BaseModel):
    """Target-sum matches before and after occurrence limiting.

    Attributes
    ----------
    matches : list[tuple[int | float, ...]]
        All unique target-sum combinations.
    limited_matches : list[tuple[int | float, ...]]
        Greedily selected matches respecting cumulative value occurrences.
    """

    matches: list[NumberGroup]
    limited_matches: list[NumberGroup]


def find_combinations(
    values: Iterable[NumberType],
    target: NumberType,
    min_size: int = 1,
    max_size: int | None = None,
) -> GroupCombinations:
    """Find target-sum combinations and an occurrence-limited subset.

    Parameters
    ----------
    values : Iterable[int | float]
        Values available for combinations.
    target : int or float
        Required sum for each combination.
    min_size : int, default=1
        Minimum number of values in a combination.
    max_size : int or None, default=None
        Maximum number of values, bounded by the input length.

    Returns
    -------
    GroupCombinations
        All matches and the subset respecting cumulative input occurrences.

    Raises
    ------
    TypeError
        If the target or an input value is not a real number.
    ValueError
        If sizes are invalid or the requested search is too large.
    """
    values = _check_numbers(target, values)
    occurrence_limits: OccurrenceLimits = dict(Counter(values))
    max_size = _check_sizes(len(values), min_size, max_size)
    _check_search_size(len(values), min_size, max_size)
    matches = _matches(values, target, min_size, max_size)
    limited_matches = _limit(matches, occurrence_limits)
    return GroupCombinations(matches=matches, limited_matches=limited_matches)


def generate_combinations(
    target: NumberType,
    min_value: NumberType = 1,
    max_value: NumberType | None = None,
    random_values: bool = True,
    min_size: int = 2,
    max_size: int | None = None,
) -> list[Combination]:
    """Generate candidate values and return their target-sum combinations.

    Parameters
    ----------
    target : int or float
        Required sum for each combination.
    min_value : int or float, default=1
        Smallest generated value.
    max_value : int or float or None, default=None
        Largest generated value. Defaults to the target.
    random_values : bool, default=True
        Generate random values instead of a consecutive range.
    min_size : int, default=2
        Minimum number of values in a combination.
    max_size : int or None, default=None
        Maximum number of values in a combination.

    Returns
    -------
    list[tuple[int | float, ...]]
        Unique target-sum combinations.

    Raises
    ------
    ValueError
        If the generated range or requested sizes are invalid.
    """
    max_value = _max(max_value, target)
    values = _values(min_value, max_value, random_values)
    return find_combinations(values, target, min_size, max_size).matches


def _max(max_value: NumberType | None, target: NumberType) -> NumberType:
    """Resolve the largest generated value.

    Parameters
    ----------
    max_value : int, float, or None
        Requested upper value limit.
    target : int or float
        Target sum.

    Returns
    -------
    int or float
        Upper limit bounded by the target.
    """
    return target if max_value is None else min(max_value, target)


def _values(
    min_value: NumberType,
    max_value: NumberType,
    random_values: bool,
) -> list[int]:
    """Generate bounded candidate integers.

    Parameters
    ----------
    min_value : int or float
        Smallest candidate value.
    max_value : int or float
        Largest candidate value.
    random_values : bool
        Whether to sample values randomly.

    Returns
    -------
    list[int]
        At most ``MAX_VALUES_LEN`` candidate values.
    """
    if random_values:
        range_length = min(int(max_value - min_value) + 1, MAX_VALUES_LEN)
        values = [
            random.randint(int(min_value), int(max_value)) for _ in range(range_length)
        ]
    else:
        values = list(range(int(min_value), int(max_value) + 1))
    return values[:MAX_VALUES_LEN]


def _check_numbers(
    target: NumberType, values: Iterable[NumberType]
) -> list[NumberType]:
    """Validate and materialize numeric inputs.

    Parameters
    ----------
    target : int or float
        Required target sum.
    values : collections.abc.Iterable[int | float]
        Candidate values.

    Returns
    -------
    list[int | float]
        Materialized candidate values.

    Raises
    ------
    TypeError
        If the target or any value is not real.
    """
    values = list(values)
    if not isinstance(target, Real):
        raise TypeError("target must be a real number")
    if any(not isinstance(value, Real) for value in values):
        raise TypeError("values must contain only real numbers")
    return values


def _check_sizes(
    value_count: int,
    min_size: int,
    max_size: int | None,
) -> int:
    """Validate sizes and resolve the maximum size.

    Parameters
    ----------
    value_count : int
        Number of candidate values.
    min_size : int
        Smallest allowed combination size.
    max_size : int or None
        Requested largest combination size.

    Returns
    -------
    int
        Valid maximum size.

    Raises
    ------
    ValueError
        If the requested sizes are invalid.
    """
    if min_size < 1:
        raise ValueError("min_size must be at least 1")
    limit = value_count if max_size is None else min(max_size, value_count)
    if limit < min_size:
        raise ValueError("max_size must be greater than or equal to min_size")
    return limit


def _check_search_size(value_count: int, min_size: int, max_size: int) -> None:
    """Reject combination searches exceeding the configured limit.

    Parameters
    ----------
    value_count : int
        Number of candidate values.
    min_size : int
        Smallest combination size.
    max_size : int
        Largest combination size.

    Returns
    -------
    None
        This function returns after a valid size check.

    Raises
    ------
    ValueError
        If the search would create too many combinations.
    """
    possible = sum(comb(value_count, size) for size in range(min_size, max_size + 1))
    if possible > MAX_COMBINATIONS:
        raise ValueError(
            f"The number of possible combinations ({possible:,}) exceeds "
            f"the maximum allowed ({MAX_COMBINATIONS:,})"
        )


def _matches(
    values: list[NumberType],
    target: NumberType,
    min_size: int,
    max_size: int,
) -> list[NumberGroup]:
    """Find unique value groups that equal the target.

    Parameters
    ----------
    values : list[int | float]
        Candidate values.
    target : int or float
        Required group sum.
    min_size : int
        Smallest group size.
    max_size : int
        Largest group size.

    Returns
    -------
    list[tuple[int | float, ...]]
        Sorted matching groups.
    """
    matches = {
        tuple(sorted(group, reverse=True))
        for size in range(min_size, max_size + 1)
        for group in combinations(values, size)
        if sum(group) == target
    }
    return sorted(sorted(matches, reverse=True), key=len)


def _limit(
    groups: list[NumberGroup],
    occurrence_limits: OccurrenceLimits,
) -> list[NumberGroup]:
    """Select groups within cumulative occurrence limits.

    Parameters
    ----------
    groups : list[tuple[int | float, ...]]
        Matching groups to select from.
    occurrence_limits : dict[int | float, int]
        Available count for each value.

    Returns
    -------
    list[tuple[int | float, ...]]
        Accepted groups.
    """
    used: Counter[NumberType] = Counter()
    accepted: list[NumberGroup] = []
    for group in groups:
        counts = Counter(group)
        if _fits_limits(counts, used, occurrence_limits):
            accepted.append(group)
            used.update(counts)
    return accepted


def _fits_limits(
    counts: Counter[NumberType],
    used: Counter[NumberType],
    occurrence_limits: OccurrenceLimits,
) -> bool:
    """Return whether a group's counts fit remaining limits.

    Parameters
    ----------
    counts : collections.Counter[int | float]
        Counts for a candidate group.
    used : collections.Counter[int | float]
        Counts already accepted.
    occurrence_limits : dict[int | float, int]
        Maximum count for each value.

    Returns
    -------
    bool
        Whether accepting the group stays within every limit.
    """
    return all(
        used[number] + count <= occurrence_limits.get(number, count)
        for number, count in counts.items()
    )
