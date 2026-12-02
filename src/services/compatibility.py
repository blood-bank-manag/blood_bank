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

# ------------------------------------------------------------
# Compatibility Map
# ------------------------------------------------------------

# ABO and RhD blood compatibility rules for red blood cell transfusions.
# Each key is a recipient blood type, and the tuple contains donor blood
# types that are compatible. The ordering matters: types listed first
# are preferred (e.g., for FEFO matching, we want to use O- blood types
# sparingly since they are very rare).

# Key medical principles:
# - O- is the "universal donor" - can give to anyone, but is very rare
# - O+ can give to A+, B+, AB+ (positive recipients)
# - A+ can receive from A+, A-, O+, O-
# - B+ can receive from B+, B-, O+, O-
# - AB+ is the "universal recipient" - can receive from anyone
# - Negative types can only receive from their own negative type
#   or O- (the universal donor)

COMPATIBILITY_MAP: dict[BloodType, tuple[BloodType, ...]] = {
    # A-negative can receive from A-negative and O-negative only
    BloodType.A_NEGATIVE: (
        BloodType.A_NEGATIVE,
        BloodType.O_NEGATIVE,
    ),

    # A-positive can receive from A-positive, A-negative, O-positive, O-negative
    BloodType.A_POSITIVE: (
        BloodType.A_POSITIVE,
        BloodType.A_NEGATIVE,
        BloodType.O_POSITIVE,
        BloodType.O_NEGATIVE,
    ),

    # B-negative can receive from B-negative and O-negative only
    BloodType.B_NEGATIVE: (
        BloodType.B_NEGATIVE,
        BloodType.O_NEGATIVE,
    ),

    # B-positive can receive from B-positive, B-negative, O-positive, O-negative
    BloodType.B_POSITIVE: (
        BloodType.B_POSITIVE,
        BloodType.B_NEGATIVE,
        BloodType.O_POSITIVE,
        BloodType.O_NEGATIVE,
    ),

    # AB-negative can receive from AB-negative, A-negative, B-negative, O-negative
    BloodType.AB_NEGATIVE: (
        BloodType.AB_NEGATIVE,
        BloodType.A_NEGATIVE,
        BloodType.B_NEGATIVE,
        BloodType.O_NEGATIVE,
    ),

    # AB-positive is the universal recipient - can receive from all types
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

    # O-negative is the universal donor - can only give O-negative
    BloodType.O_NEGATIVE: (
        BloodType.O_NEGATIVE,
    ),

    # O-positive can give to O-positive, A-positive, B-positive, AB-positive
    BloodType.O_POSITIVE: (
        BloodType.O_POSITIVE,
        BloodType.O_NEGATIVE,
    ),
}


# ------------------------------------------------------------
# Helper Functions
# ------------------------------------------------------------


def _normalize_blood_type(value: BloodType | str) -> BloodType:
    """Convert a valid string or BloodType into a BloodType enum.

    This helper ensures that both string inputs (like "A+") and
    BloodType enum members are handled consistently.

    The conversion logic:
    1. If already a BloodType enum, return it as-is
    2. If a string, validate it using the central validate_blood_type
       function, which checks against the 8 valid blood types

    This normalization step is used by both compatible_donor_types()
    and can_receive() to ensure the blood type is always an enum before
    looking it up in the compatibility map.

    Args:
        value: Either a BloodType enum member or a string like "A+"

    Returns:
        A BloodType enum member

    Raises:
        ValidationError: If the string isn't a valid blood type
    """
    if isinstance(value, BloodType):
        return value
    return validate_blood_type(value)


def compatible_donor_types(
    blood_type: BloodType | str,
) -> list[BloodType]:
    """Return ordered compatible donor blood types for a recipient.

    This is the main lookup function used when matching blood units
    to a request. It returns a list of blood types that would be
    compatible with the given recipient type.

    The ordering is important: types appearing earlier in the list
    are preferred matches. This is useful for:
    - FEFO (First Expired, First Out) matching: we want to use
      older stock first, but also prefer types that are more common
    - Preserving rare blood types: O- is listed last whenever possible
      since it's very rare and should be saved for situations where
      it's absolutely necessary

    The ordering starts with the identical blood type, then includes
    other compatible types in a logical order.

    Args:
        blood_type: The recipient's blood type (e.g., "A+", BloodType.A_POSITIVE)

    Returns:
        A list of BloodType enum members that are compatible,
        ordered by preference (most preferred first).

    Example:
        >>> compatible_donor_types("A+")
        [BloodType.A_POSITIVE, BloodType.A_NEGATIVE, BloodType.O_POSITIVE, BloodType.O_NEGATIVE]
    """
    recipient = _normalize_blood_type(blood_type)

    return list(COMPATIBILITY_MAP[recipient])


def can_receive(
    blood_type: BloodType | str,
    donor_blood_type: BloodType | str,
) -> bool:
    """Check whether a donor blood type is ABO/RhD compatible.

    This is a simple yes/no check: can the recipient with blood_type
    receive blood from a donor with donor_blood_type?

    Uses the COMPATIBILITY_MAP to determine compatibility based on
    ABO and RhD rules.

    Args:
        blood_type: The recipient's blood type
        donor_blood_type: The donor's blood type

    Returns:
        True if the donor's blood type is compatible for the recipient,
        False otherwise

    Example:
        >>> can_receive("A+", "O-")
        True
        >>> can_receive("A+", "B-")
        False
    """
    recipient = _normalize_blood_type(blood_type)
    donor = _normalize_blood_type(donor_blood_type)

    return donor in COMPATIBILITY_MAP[recipient]