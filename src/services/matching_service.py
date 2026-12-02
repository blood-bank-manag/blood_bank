"""
Writer: Moaaz Sabry
Writer: Ayman Mohammed
Matching Service.

Defines ABO and RhD compatibility rules for red blood
cell transfusions.
"""

from datetime import date

from ..core import BloodUnitStatus
from ..models import BloodUnit, Request
from .compatibility import BloodType, compatible_donor_types


def match_request_to_units(
    request: Request,
    available_units: list[BloodUnit],
) -> list[BloodUnit]:
    """Find compatible blood units for a request using FEFO prioritization.

    This function matches blood units to a medical request, following
    the FEFO (First Expired, First Out) principle: units that expire
    sooner should be used first to minimize waste.

    Key prioritization rules:
    1. Units are sorted primarily by expiration date (earliest first)
    2. When multiple units expire on the same date, O- blood type
       units are deprioritized (moved to the end of the sorted list)
       because O- is very rare and should be preserved for situations
       where it's essential (e.g., patients who can only receive O- blood)

    The function filters units based on:
    - Status: Only AVAILABLE units are considered
    - Expiration: Units that have already expired are skipped
    - Compatibility: The unit's blood type must be compatible with
      the request's required blood type

    Args:
        request: The medical request specifying blood type needed,
                 number of units, and urgency level
        available_units: List of BloodUnit objects currently in inventory
                         that could potentially be matched

    Returns:
        A list of up to `request.remaining()` BloodUnit objects that:
        - Are AVAILABLE (not already issued or expired)
        - Have not yet expired (expire date is in the future)
        - Match the request's required blood type
        - Are sorted by expiration date (earliest first),
          with O- types deprioritized when dates are equal

        Returns an empty list if no compatible units are available
        or if the request has already been fully fulfilled.
    """

    # Calculate how many units are still needed for this request.
    # The remaining() method returns units - issued_count.
    needed_count = request.remaining()

    # If the request has already been fulfilled (no units remaining),
    # or if we already have enough units, return early.
    if needed_count <= 0:
        return []

    # Determine which blood types are compatible with the request.
    # This creates a set for efficient lookup during the unit filtering.
    compatible_types = set(
        compatible_donor_types(request.blood_type)
    )

    # Get today's date for expiration checking.
    today = date.today()

    # Collect units that pass all the validation filters.
    valid_units = []

    # Iterate through all available units and apply filters.
    for unit in available_units:
        # Skip units that are not in AVAILABLE status.
        # Already-issued or expired units can't be used.
        if unit.status != BloodUnitStatus.AVAILABLE:
            continue

        # Skip units that have already expired.
        # Expired units should be removed from inventory or marked separately.
        if unit.expires <= today:
            continue

        # Skip units whose blood type isn't compatible with the request.
        # The request specifies a needed blood type, and only units
        # of compatible types can be used.
        if unit.blood_type not in compatible_types:
            continue

        # If the unit passes all filters, add it to the valid list.
        valid_units.append(unit)

    # Sort the valid units by expiration date, with a secondary
    # sort key that deprioritizes O- blood type.
    #
    # The sort key is a tuple: (expiration_date, is_O_negative)
    # - Primary: expiration date (earliest first = FEFO)
    # - Secondary: is_O_negative (False = 0, True = 1)
    #
    # Since False (0) < True (1), non-O- types will come before
    # O- types when expiration dates are equal. This helps preserve
    # the very rare O- blood type for situations where it's essential.
    valid_units.sort(
        key=lambda unit: (unit.expires, unit.blood_type == BloodType.O_NEGATIVE)
    )

    # Return up to the needed number of units.
    # If there are fewer valid units than needed, returns all valid units.
    # If there are more valid units than needed, returns just the first `needed_count`.
    return valid_units[:needed_count]