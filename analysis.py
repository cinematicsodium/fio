from typing import Hashable, TypeVar

T = TypeVar("T", bound=Hashable)


def get_set_operation_data(
    set_a: set[T],
    set_b: set[T],
) -> dict[str, object]:
    """Return set data, set operation results, and set relationships."""

    def set_data(items: set[T]) -> dict[str, object]:
        return {
            "count": len(items),
            "items": items,
        }

    return {
        "set_a": set_data(set_a),
        "set_b": set_data(set_b),

        "shared": set_data(set_a & set_b),
        "combined": set_data(set_a | set_b),

        "only_in_set_a": set_data(set_a - set_b),
        "only_in_set_b": set_data(set_b - set_a),
        "not_shared": set_data(set_a ^ set_b),

        "relationships": {
            "are_equal": set_a == set_b,
            "are_disjoint": set_a.isdisjoint(set_b),

            "set_a_is_subset": set_a.issubset(set_b),
            "set_b_is_subset": set_b.issubset(set_a),

            "set_a_is_proper_subset": set_a < set_b,
            "set_b_is_proper_subset": set_b < set_a,

            "set_a_is_superset": set_a.issuperset(set_b),
            "set_b_is_superset": set_b.issuperset(set_a),

            "set_a_is_proper_superset": set_a > set_b,
            "set_b_is_proper_superset": set_b > set_a,
        },
    }
