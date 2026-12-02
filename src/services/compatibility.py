
"""
Writer: Moaaz Sabry
Writer: Ayman Mohammed

Red Blood Cell Compatibility Module.

Defines ABO and RhD compatibility rules for red blood
cell transfusions.
"""

from ..core import (
    BloodType,
    validate_blood_type,
)

COMPATIBILITY_MAP: dict[BloodType, tuple[BloodType, ...]] = {
    BloodType.A_NEGATIVE: (
        BloodType.A_NEGATIVE,
        BloodType.O_NEGATIVE,
    ),

    BloodType.A_POSITIVE: (
        BloodType.A_POSITIVE,
        BloodType.A_NEGATIVE,
        BloodType.O_POSITIVE,
        BloodType.O_NEGATIVE,
    ),

    BloodType.B_NEGATIVE: (
        BloodType.B_NEGATIVE,
        BloodType.O_NEGATIVE,
    ),

    BloodType.B_POSITIVE: (
        BloodType.B_POSITIVE,
        BloodType.B_NEGATIVE,
        BloodType.O_POSITIVE,
        BloodType.O_NEGATIVE,
    ),

    BloodType.AB_NEGATIVE: (
        BloodType.AB_NEGATIVE,
        BloodType.A_NEGATIVE,
        BloodType.B_NEGATIVE,
        BloodType.O_NEGATIVE,
    ),

    BloodType.AB_POSITIVE: (
        BloodType.AB_POSITIVE,
        BloodType.AB_NEGATIVE,
        BloodType.A_POSITIVE,
        BloodType.A_NEGATIVE,
        BloodType.B_POSITIVE,
        BloodType.B_NEGATIVE,
        BloodType.O_POSITIVE,
        BloodType.O_NEGATIVE,
    ),

    BloodType.O_NEGATIVE: (
        BloodType.O_NEGATIVE,
    ),

    BloodType.O_POSITIVE: (
        BloodType.O_POSITIVE,
        BloodType.O_NEGATIVE,
    ),
}


def _normalize_blood_type(value: BloodType | str) -> BloodType:
    """Convert a valid string or BloodType into a BloodType enum."""

    if isinstance(value, BloodType):
        return value

    if not isinstance(value, str):
        raise TypeError("Blood type must be a string or BloodType.")

    return validate_blood_type(value)


def compatible_donor_types(
    blood_type: BloodType | str,
) -> list[BloodType]:
    """
    Return ordered compatible donor blood types for a recipient.

    The ordering starts with the identical blood type.
    """

    recipient = _normalize_blood_type(blood_type)

    return list(COMPATIBILITY_MAP[recipient])


def can_receive(
    blood_type: BloodType | str,
    donor_blood_type: BloodType | str,
) -> bool:
    """Check whether a donor blood type is ABO/RhD compatible."""

    recipient = _normalize_blood_type(blood_type)
    donor = _normalize_blood_type(donor_blood_type)

    return donor in COMPATIBILITY_MAP[recipient]
