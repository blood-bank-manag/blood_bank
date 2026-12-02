from datetime import date

import pytest

from src.core import BloodType, RequestStatus, ValidationError
from src.models import Request


@pytest.fixture
def valid_request_data() -> dict[str, object]:
    return {
        "id": 12,
        "hospital": "Cairo Hospital",
        "blood_type": "O+",
        "units": 3,
        "urgent": True,
        "status": "pending",
        "created_at": date(2026, 11, 20),
        "issued_count": 1,
    }


def test_constructor_accepts_string_enum_and_date_values(
    valid_request_data: dict[str, object],
) -> None:
    request = Request(**valid_request_data)

    assert request.id == 12
    assert request.hospital == "Cairo Hospital"
    assert request.blood_type is BloodType.O_POSITIVE
    assert request.units == 3
    assert request.urgent is True
    assert request.status is RequestStatus.PENDING
    assert request.created_at == date(2026, 11, 20)
    assert request.issued_count == 1


def test_constructor_accepts_enum_values(valid_request_data: dict[str, object]) -> None:
    valid_request_data["blood_type"] = BloodType.A_NEGATIVE
    valid_request_data["status"] = RequestStatus.CANCELLED
    valid_request_data["created_at"] = "2026-11-21"

    request = Request(**valid_request_data)

    assert request.blood_type is BloodType.A_NEGATIVE
    assert request.status is RequestStatus.CANCELLED
    assert request.created_at == date(2026, 11, 21)


def test_hospital_is_stripped(valid_request_data: dict[str, object]) -> None:
    valid_request_data["hospital"] = "  Cairo Hospital  "

    request = Request(**valid_request_data)

    assert request.hospital == "Cairo Hospital"


@pytest.mark.parametrize("request_id", [0, -1, True, 1.5, "12"])
def test_constructor_rejects_invalid_id(
    valid_request_data: dict[str, object],
    request_id: object,
) -> None:
    valid_request_data["id"] = request_id

    with pytest.raises(ValidationError, match="positive integer|is required"):
        Request(**valid_request_data)


@pytest.mark.parametrize("hospital", ["", "   ", None, 123])
def test_constructor_rejects_invalid_hospital(
    valid_request_data: dict[str, object],
    hospital: object,
) -> None:
    valid_request_data["hospital"] = hospital

    with pytest.raises(ValidationError, match="hospital is required"):
        Request(**valid_request_data)


@pytest.mark.parametrize("blood_type", ["X+", "", "AB"])
def test_constructor_rejects_invalid_blood_type_string(
    valid_request_data: dict[str, object],
    blood_type: str,
) -> None:
    valid_request_data["blood_type"] = blood_type

    with pytest.raises(ValueError, match="Invalid blood type"):
        Request(**valid_request_data)


def test_constructor_rejects_invalid_blood_type_object(
    valid_request_data: dict[str, object],
) -> None:
    valid_request_data["blood_type"] = object()

    with pytest.raises(ValidationError, match="Invalid blood type"):
        Request(**valid_request_data)


@pytest.mark.parametrize("units", [0, -1, True, 2.5, "3"])
def test_constructor_rejects_invalid_units(
    valid_request_data: dict[str, object],
    units: object,
) -> None:
    valid_request_data["units"] = units

    with pytest.raises(ValidationError, match="positive number"):
        Request(**valid_request_data)


@pytest.mark.parametrize("urgent", [0, 1, "true", None])
def test_constructor_rejects_non_boolean_urgent(
    valid_request_data: dict[str, object],
    urgent: object,
) -> None:
    valid_request_data["urgent"] = urgent

    with pytest.raises(ValidationError, match="urgent must be a boolean"):
        Request(**valid_request_data)


@pytest.mark.parametrize("status", ["pendingx", "", None])
def test_constructor_rejects_invalid_status(
    valid_request_data: dict[str, object],
    status: object,
) -> None:
    valid_request_data["status"] = status

    with pytest.raises(ValidationError, match="Invalid value for status"):
        Request(**valid_request_data)


@pytest.mark.parametrize("created_at", [None, "11-20-2026", 20261120])
def test_constructor_rejects_invalid_created_at(
    valid_request_data: dict[str, object],
    created_at: object,
) -> None:
    valid_request_data["created_at"] = created_at

    with pytest.raises(ValidationError, match="Date must be YYYY-MM-DD"):
        Request(**valid_request_data)


@pytest.mark.parametrize("issued_count", [-1, 4, True, 1.5, "1"])
def test_constructor_rejects_invalid_issued_count(
    valid_request_data: dict[str, object],
    issued_count: object,
) -> None:
    valid_request_data["issued_count"] = issued_count

    with pytest.raises(ValidationError, match="positive number"):
        Request(**valid_request_data)


def test_remaining_and_complete_methods() -> None:
    pending = Request(
        id=1,
        hospital="Cairo Hospital",
        blood_type="A+",
        units=4,
        urgent=False,
        status="pending",
        created_at="2026-11-20",
        issued_count=1,
    )
    complete = Request(
        id=2,
        hospital="Giza Hospital",
        blood_type="A+",
        units=2,
        urgent=False,
        status="fulfilled",
        created_at="2026-11-20",
        issued_count=2,
    )

    assert pending.remaining() == 3
    assert pending.is_pending()
    assert not pending.is_complete()
    assert complete.remaining() == 0
    assert complete.is_complete()
    assert not complete.is_pending()


def test_property_setters_validate_and_normalize_values(
    valid_request_data: dict[str, object],
) -> None:
    request = Request(**valid_request_data)

    request.hospital = "  Giza Hospital "
    request.blood_type = "AB-"
    request.units = 5
    request.urgent = False
    request.status = "cancelled"
    request.created_at = "2026-11-22"
    request.issued_count = 2

    assert request.hospital == "Giza Hospital"
    assert request.blood_type is BloodType.AB_NEGATIVE
    assert request.units == 5
    assert request.urgent is False
    assert request.status is RequestStatus.CANCELLED
    assert request.created_at == date(2026, 11, 22)
    assert request.issued_count == 2


def test_from_dict_converts_serialized_values() -> None:
    request = Request.from_dict(
        {
            "id": 20,
            "hospital": "Alexandria Hospital",
            "blood_type": "B-",
            "units": 2,
            "urgent": True,
            "status": "pending",
            "created_at": "2026-11-23",
            "issued_count": 0,
        }
    )

    assert request.blood_type is BloodType.B_NEGATIVE
    assert request.status is RequestStatus.PENDING
    assert request.created_at == date(2026, 11, 23)


def test_to_dict_serializes_values_and_round_trips(
    valid_request_data: dict[str, object],
) -> None:
    request = Request(**valid_request_data)

    serialized = request.to_dict()

    assert serialized == {
        "id": 12,
        "hospital": "Cairo Hospital",
        "blood_type": "O+",
        "units": 3,
        "urgent": True,
        "status": "pending",
        "created_at": "2026-11-20",
        "issued_count": 1,
        "remaining": 2,
    }
    assert Request.from_dict(serialized).to_dict() == serialized


def test_from_dict_reports_missing_required_fields() -> None:
    with pytest.raises(ValidationError, match="Missing required fields"):
        Request.from_dict({"id": 1})


@pytest.mark.parametrize(
    "data",
    [
        None,
        [],
        {},
        {
            "id": 1,
            "hospital": "Cairo Hospital",
            "blood_type": "X+",
            "units": 2,
            "urgent": False,
            "status": "pending",
            "created_at": "2026-11-20",
            "issued_count": 0,
        },
    ],
)
def test_validate_request_fields_rejects_invalid_data(data: object) -> None:
    assert not Request.validate_request_fields(data)


def test_validate_request_fields_accepts_valid_data(
    valid_request_data: dict[str, object],
) -> None:
    assert Request.validate_request_fields(valid_request_data)
