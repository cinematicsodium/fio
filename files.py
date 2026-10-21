"""Fuzzy name comparison and interactive employee selection."""

from collections.abc import Collection

from rapidfuzz import fuzz
from rich.console import Console
from tabulate import tabulate

import fio

from .models import Employee

MAX_CANDIDATES = 10
TABLE_HEADERS = ["Index", "Name", "EID", "Org Code"]
console = Console()
print = console.print


def fuzzy_normalize(obj: object) -> str:
    """Normalize an object for fuzzy matching.

    Parameters
    ----------
    obj : object
        Object to normalize.

    Returns
    -------
    str
        Uppercase string containing only alphanumeric tokens.
    """
    return fio.extract_alnums(str(obj), out=str, sep=" ").upper()


def fuzzy_match(
    a: object,
    b: object,
    score_cutoff: float | None = 75.0,
) -> float:
    """Calculate a fuzzy token match ratio.

    Parameters
    ----------
    a : object
        First object to compare.
    b : object
        Second object to compare.
    score_cutoff : float or None, default=75.0
        Minimum score to return, or ``None`` to disable the cutoff.

    Returns
    -------
    float
        Match ratio from 0 to 100.
    """
    return fuzz.token_set_ratio(
        str(a), str(b), processor=fuzzy_normalize, score_cutoff=score_cutoff
    )


def select_employee(name: str, candidates: list[Employee]) -> Employee | None:
    """Prompt the user to select an employee candidate.

    Parameters
    ----------
    name : str
        Search text shown to the user.
    candidates : list[Employee]
        Employee records to choose from.

    Returns
    -------
    Employee or None
        Selected employee, or ``None`` when skipped.
    """

    candidates = sorted(
        candidates,
        key=lambda employee: (
            -fuzzy_match(name, employee.full_name),
            employee.full_name,
        ),
    )
    separator = "-" * 50
    print(
        f"{separator}\n"
        f"Search results for {name!r}:\n"
        f"{separator}\n\n"
        f"{format_candidates(candidates)}\n"
        "Select a record by number or press 'Enter' to skip."
    )
    while True:
        answer = input("Selection: ").strip()
        if not answer:
            return None
        try:
            index = int(answer) - 1
            if index < 0:
                raise ValueError
            return candidates[index]
        except (ValueError, IndexError):
            print(f"Invalid selection: {answer!r}")


def format_candidates(candidates: Collection[Employee]) -> str:
    """Format employee candidates as a selection table.

    Parameters
    ----------
    candidates : Collection of Employee
        Records in selection order.

    Returns
    -------
    str
        Table of one-based indexes, names, IDs, and organization codes.
    """
    rows = [
        [index, employee.full_name, employee.eid, employee.org_code]
        for index, employee in enumerate(candidates, start=1)
    ]
    return tabulate(
        rows,
        headers=TABLE_HEADERS,
        tablefmt="simple",
    )
