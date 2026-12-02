
"""
Writer: Moaaz Sabry
Writer: Ayman Mohammed
Matching Service.
"""

from datetime import date

from ..core import BloodUnitStatus
from ..models import BloodUnit, Request
from .compatibility import compatible_donor_types


def match_request_to_units(
    request: Request,
    available_units: list[BloodUnit],
) -> list[BloodUnit]:
    """
    Find compatible blood units for a request.

    Uses FEFO (First Expired, First Out) to prioritize
    units with the earliest expiration date.

    Returns up to the required number of matching units.
    """

    if not isinstance(request, Request):
        raise TypeError("request must be a Request instance.")

    if available_units is None:
        raise ValueError("Available units cannot be None.")

    if not isinstance(available_units, list):
        raise TypeError("available_units must be a list.")

    needed_count = request.remaining()

    if needed_count <= 0:
        return []

    compatible_types = set(
        compatible_donor_types(request.blood_type)
    )

    today = date.today()

    valid_units = []

    for unit in available_units:
        if not isinstance(unit, BloodUnit):
            raise TypeError(
                "available_units must contain only BloodUnit instances."
            )

        if unit.status != BloodUnitStatus.AVAILABLE:
            continue

        if unit.expires <= today:
            continue

        if unit.blood_type not in compatible_types:
            continue

        valid_units.append(unit)

    valid_units.sort(key=lambda unit: unit.expires)

    return valid_units[:needed_count]
