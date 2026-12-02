from datetime import date, timedelta

import pytest

from src.core import (
    BloodType,
    BloodUnitStatus,
    Rules,
    ValidationError,
)
from src.models import BloodUnit


@pytest.fixture
def valid_unit_data() -> dict[str, object]:
    return {
        "id": 101,
        "barcode": "U-101",
        "donor_id": 7,
        "blood_type": "O+",
        "collected": date.today() - timedelta(days=10),
        "expires": date.today() + timedelta(days=20),
        "status": BloodUnitStatus.AVAILABLE,
        "request_id": None,
    }


def test_constructor_accepts_string_enum_and_date_values(
    valid_unit_data: dict[str, object],
) -> None:
    unit = BloodUnit(**valid_unit_data)

    assert unit.id == 101
    assert unit.barcode == "U-101"
    assert unit.donor_id == 7
    assert unit.blood_type is BloodType.O_POSITIVE
    assert unit.status is BloodUnitStatus.AVAILABLE
    assert unit.request_id is None


def test_constructor_accepts_string_status(valid_unit_data: dict[str, object]) -> None:
    valid_unit_data["status"] = "issued"

    unit = BloodUnit(**valid_unit_data)

    assert unit.status is BloodUnitStatus.ISSUED


@pytest.mark.parametrize("unit_id", [0, -1, True, 1.5, "101"])
def test_constructor_rejects_invalid_id(
    valid_unit_data: dict[str, object],
    unit_id: object,
) -> None:
    valid_unit_data["id"] = unit_id

    with pytest.raises(ValidationError, match="Invalid value for id"):
        BloodUnit(**valid_unit_data)


@pytest.mark.parametrize("barcode", ["", "U-10", "U-1000", "X-101", None])
def test_constructor_rejects_invalid_barcode(
    valid_unit_data: dict[str, object],
    barcode: object,
) -> None:
    valid_unit_data["barcode"] = barcode

    with pytest.raises(ValidationError, match="Must be in the format"):
        BloodUnit(**valid_unit_data)


@pytest.mark.parametrize("donor_id", [0, -1, True, 1.5, "7"])
def test_constructor_rejects_invalid_donor_id(
    valid_unit_data: dict[str, object],
    donor_id: object,
) -> None:
    valid_unit_data["donor_id"] = donor_id

    with pytest.raises(ValidationError, match="Invalid value for donor_id"):
        BloodUnit(**valid_unit_data)


@pytest.mark.parametrize("blood_type", ["X+", "", "AB"])
def test_constructor_rejects_invalid_blood_type_string(
    valid_unit_data: dict[str, object],
    blood_type: str,
) -> None:
    valid_unit_data["blood_type"] = blood_type

    with pytest.raises(ValueError, match="Invalid blood type"):
        BloodUnit(**valid_unit_data)


def test_constructor_rejects_invalid_blood_type_object(
    valid_unit_data: dict[str, object],
) -> None:
    valid_unit_data["blood_type"] = object()

    with pytest.raises(ValidationError, match="Invalid blood type"):
        BloodUnit(**valid_unit_data)


def test_constructor_rejects_collected_date_in_future(
    valid_unit_data: dict[str, object],
) -> None:
    valid_unit_data["collected"] = date.today() + timedelta(days=1)

    with pytest.raises(ValidationError, match="Date cannot be in the future"):
        BloodUnit(**valid_unit_data)


@pytest.mark.parametrize("collected", [None, 20261120, "11-20-2026"])
def test_constructor_rejects_invalid_collected_value(
    valid_unit_data: dict[str, object],
    collected: object,
) -> None:
    valid_unit_data["collected"] = collected

    with pytest.raises((ValidationError, ValueError)):
        BloodUnit(**valid_unit_data)


@pytest.mark.parametrize("expires", [None, 20261120, "11-20-2026"])
def test_constructor_rejects_invalid_expiration_value(
    valid_unit_data: dict[str, object],
    expires: object,
) -> None:
    valid_unit_data["expires"] = expires

    with pytest.raises((ValidationError, ValueError)):
        BloodUnit(**valid_unit_data)


def test_constructor_rejects_expiration_equal_to_or_before_collection(
    valid_unit_data: dict[str, object],
) -> None:
    collected = date.today() - timedelta(days=10)
    valid_unit_data["collected"] = collected

    for expires in (collected, collected - timedelta(days=1)):
        valid_unit_data["expires"] = expires
        with pytest.raises(
            ValidationError,
            match="Expiration date must be after collection date",
        ):
            BloodUnit(**valid_unit_data)


@pytest.mark.parametrize("status", ["unknown", "", None, 1])
def test_constructor_rejects_invalid_status(
    valid_unit_data: dict[str, object],
    status: object,
) -> None:
    valid_unit_data["status"] = status

    with pytest.raises(ValidationError, match="Invalid value for status"):
        BloodUnit(**valid_unit_data)


@pytest.mark.parametrize("request_id", [0, -1, True, 1.5, "12"])
def test_constructor_rejects_invalid_request_id(
    valid_unit_data: dict[str, object],
    request_id: object,
) -> None:
    valid_unit_data["request_id"] = request_id

    with pytest.raises(ValidationError, match="Invalid value for request_id"):
        BloodUnit(**valid_unit_data)


def test_constructor_accepts_none_request_id(
    valid_unit_data: dict[str, object],
) -> None:
    valid_unit_data["request_id"] = None

    assert BloodUnit(**valid_unit_data).request_id is None


def test_expiration_helpers(valid_unit_data: dict[str, object]) -> None:
    today = date.today()
    valid_unit_data["expires"] = today + timedelta(days=3)
    unit = BloodUnit(**valid_unit_data)

    assert unit.days_left() == 3
    assert unit.is_expiring_soon()
    assert not unit.is_expired

    valid_unit_data["expires"] = today - timedelta(days=1)
    expired = BloodUnit(
        id=valid_unit_data["id"],
        barcode=valid_unit_data["barcode"],
        donor_id=valid_unit_data["donor_id"],
        blood_type=valid_unit_data["blood_type"],
        collected=valid_unit_data["collected"],
        expires=valid_unit_data["expires"],
        status=BloodUnitStatus.AVAILABLE,
    )

    assert expired.is_expired
    assert not expired.is_expiring_soon()
    assert expired.status is BloodUnitStatus.EXPIRED


def test_create_new_sets_shelf_life_and_status() -> None:
    collected = date.today() - timedelta(days=5)

    unit = BloodUnit.create_new(
        id=201,
        barcode="U-201",
        donor_id=8,
        blood_type=BloodType.A_POSITIVE,
        collected=collected,
    )

    assert unit.collected == collected
    assert unit.expires == collected + timedelta(
        days=Rules.BLOOD_SHELF_LIFE_IN_DAYS.value
    )
    assert unit.status is BloodUnitStatus.AVAILABLE
    assert unit.request_id is None


@pytest.mark.parametrize("number", [0, -1, 1000, True, 1.5, "1"])
def test_make_barcode_rejects_invalid_number(number: object) -> None:
    with pytest.raises(ValidationError, match="Invalid unit number"):
        BloodUnit.make_barcode(number)


@pytest.mark.parametrize(
    ("number", "expected"),
    [(1, "U-001"), (42, "U-042"), (999, "U-999")],
)
def test_make_barcode_formats_valid_number(number: int, expected: str) -> None:
    assert BloodUnit.make_barcode(number) == expected


def test_property_setters_validate_and_normalize_values(
    valid_unit_data: dict[str, object],
) -> None:
    unit = BloodUnit(**valid_unit_data)

    unit.barcode = "U-222"
    unit.donor_id = 9
    unit.blood_type = "AB-"
    unit.collected = date.today() - timedelta(days=2)
    unit.expires = date.today() + timedelta(days=30)
    unit.status = "issued"
    unit.request_id = 12

    assert unit.barcode == "U-222"
    assert unit.donor_id == 9
    assert unit.blood_type is BloodType.AB_NEGATIVE
    assert unit.status is BloodUnitStatus.ISSUED
    assert unit.request_id == 12


def test_from_dict_accepts_serialized_status_and_round_trips(
    valid_unit_data: dict[str, object],
) -> None:
    valid_unit_data["status"] = "available"
    valid_unit_data["collected"] = "2026-11-20"
    valid_unit_data["expires"] = "2026-12-20"

    unit = BloodUnit.from_dict(valid_unit_data)

    assert unit.status is BloodUnitStatus.AVAILABLE
    assert unit.to_dict() == valid_unit_data


def test_from_dict_reports_missing_required_fields() -> None:
    with pytest.raises(ValidationError, match="Missing required fields"):
        BloodUnit.from_dict({"id": 1})


def test_from_dict_rejects_non_dictionary() -> None:
    with pytest.raises(ValidationError, match="Expected a dictionary"):
        BloodUnit.from_dict([])
