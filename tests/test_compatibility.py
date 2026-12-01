import pytest

from src.core import BloodType
from src.services.compatibility import can_receive, compatible_donor_types


@pytest.mark.parametrize(
    ("recipient", "expected"),
    [
        (
            BloodType.A_NEGATIVE,
            [BloodType.A_NEGATIVE, BloodType.O_NEGATIVE],
        ),
        (
            BloodType.A_POSITIVE,
            [
                BloodType.A_POSITIVE,
                BloodType.A_NEGATIVE,
                BloodType.O_POSITIVE,
                BloodType.O_NEGATIVE,
            ],
        ),
        (
            BloodType.B_NEGATIVE,
            [BloodType.B_NEGATIVE, BloodType.O_NEGATIVE],
        ),
        (
            BloodType.B_POSITIVE,
            [
                BloodType.B_POSITIVE,
                BloodType.B_NEGATIVE,
                BloodType.O_POSITIVE,
                BloodType.O_NEGATIVE,
            ],
        ),
        (
            BloodType.AB_NEGATIVE,
            [
                BloodType.AB_NEGATIVE,
                BloodType.A_NEGATIVE,
                BloodType.B_NEGATIVE,
                BloodType.O_NEGATIVE,
            ],
        ),
        (
            BloodType.AB_POSITIVE,
            [
                BloodType.AB_POSITIVE,
                BloodType.AB_NEGATIVE,
                BloodType.A_POSITIVE,
                BloodType.A_NEGATIVE,
                BloodType.B_POSITIVE,
                BloodType.B_NEGATIVE,
                BloodType.O_POSITIVE,
                BloodType.O_NEGATIVE,
            ],
        ),
        (BloodType.O_NEGATIVE, [BloodType.O_NEGATIVE]),
        (
            BloodType.O_POSITIVE,
            [BloodType.O_POSITIVE, BloodType.O_NEGATIVE],
        ),
    ],
)
def test_compatible_donor_types_for_every_blood_type(
    recipient: BloodType,
    expected: list[BloodType],
) -> None:
    assert compatible_donor_types(recipient) == expected


@pytest.mark.parametrize(
    ("recipient", "expected"),
    [
        ("A-", [BloodType.A_NEGATIVE, BloodType.O_NEGATIVE]),
        ("AB+", [
            BloodType.AB_POSITIVE,
            BloodType.AB_NEGATIVE,
            BloodType.A_POSITIVE,
            BloodType.A_NEGATIVE,
            BloodType.B_POSITIVE,
            BloodType.B_NEGATIVE,
            BloodType.O_POSITIVE,
            BloodType.O_NEGATIVE,
        ]),
        ("O-", [BloodType.O_NEGATIVE]),
    ],
)
def test_compatible_donor_types_accepts_blood_type_strings(
    recipient: str,
    expected: list[BloodType],
) -> None:
    assert compatible_donor_types(recipient) == expected


@pytest.mark.parametrize(
    ("recipient", "donor", "expected"),
    [
        (BloodType.A_POSITIVE, BloodType.A_POSITIVE, True),
        (BloodType.A_POSITIVE, BloodType.O_NEGATIVE, True),
        (BloodType.A_POSITIVE, BloodType.B_POSITIVE, False),
        ("O+", "O-", True),
        ("O+", "A+", False),
        (BloodType.O_NEGATIVE, "O-", True),
        ("AB+", "A+", True),
    ],
)
def test_can_receive(
    recipient: BloodType | str,
    donor: BloodType | str,
    expected: bool,
) -> None:
    assert can_receive(recipient, donor) is expected


@pytest.mark.parametrize("blood_type", ["X+", "", "AB"])
def test_compatible_donor_types_rejects_invalid_strings(
    blood_type: str,
) -> None:
    with pytest.raises(ValueError, match="Invalid blood type"):
        compatible_donor_types(blood_type)


@pytest.mark.parametrize("blood_type", ["X+", "", "AB"])
def test_can_receive_rejects_invalid_donor_strings(
    blood_type: str,
) -> None:
    with pytest.raises(ValueError, match="Invalid blood type"):
        can_receive(BloodType.O_POSITIVE, blood_type)
