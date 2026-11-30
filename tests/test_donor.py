from datetime import date, timedelta

import pytest

from src.core import BloodType, ValidationError
from src.models.donor import Donor


@pytest.fixture
def valid_donor_data() -> dict[str, object]:
    return {
        "id": 7,
        "name": "Alex Smith",
        "blood_type": "O-",
        "birth_date": date(1990, 4, 12),
        "weight_kg": 65.5,
        "phone": "01012345678",
        "last_donation": date(2024, 1, 15),
    }


def test_constructor_accepts_blood_type_string_and_date_values(
    valid_donor_data: dict[str, object],
) -> None:
    donor = Donor(**valid_donor_data)

    assert donor.id == 7
    assert donor.name == "Alex Smith"
    assert donor.blood_type is BloodType.O_NEGATIVE
    assert donor.birth_date == date(1990, 4, 12)
    assert donor.weight_kg == 65.5
    assert donor.phone == "01012345678"
    assert donor.last_donation == date(2024, 1, 15)


def test_constructor_accepts_blood_type_enum_and_last_donation_string(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["blood_type"] = BloodType.A_POSITIVE
    valid_donor_data["last_donation"] = "2024-01-15"

    donor = Donor(**valid_donor_data)

    assert donor.blood_type is BloodType.A_POSITIVE
    assert donor.last_donation == date(2024, 1, 15)


def test_constructor_accepts_no_previous_donation(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["last_donation"] = None

    donor = Donor(**valid_donor_data)

    assert donor.last_donation is None


def test_constructor_defaults_last_donation_to_none(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data.pop("last_donation")

    donor = Donor(**valid_donor_data)

    assert donor.last_donation is None


def test_from_dict_converts_blood_type_and_date_strings() -> None:
    donor = Donor.from_dict(
        {
            "id": 8,
            "name": "Sam Lee",
            "blood_type": "A+",
            "birth_date": "1985-09-20",
            "weight_kg": 70,
            "phone": "01012345678",
            "last_donation": "2024-01-15",
        }
    )

    assert donor.blood_type is BloodType.A_POSITIVE
    assert donor.birth_date == date(1985, 9, 20)
    assert donor.last_donation == date(2024, 1, 15)


def test_from_dict_defaults_last_donation_to_none() -> None:
    donor = Donor.from_dict(
        {
            "id": 9,
            "name": "Sam Lee",
            "blood_type": "A+",
            "birth_date": "1985-09-20",
            "weight_kg": 70,
            "phone": "01012345678",
        }
    )

    assert donor.last_donation is None


@pytest.mark.parametrize("donor_id", [0, -1])
def test_constructor_rejects_non_positive_id(
    valid_donor_data: dict[str, object], donor_id: int
) -> None:
    valid_donor_data["id"] = donor_id

    with pytest.raises(ValidationError, match="positive integer"):
        Donor(**valid_donor_data)


@pytest.mark.parametrize("name", ["", "   ", "Alex1", "Alex-Smith"])
def test_constructor_rejects_invalid_name(
    valid_donor_data: dict[str, object], name: str
) -> None:
    valid_donor_data["name"] = name

    with pytest.raises(ValidationError, match="Name"):
        Donor(**valid_donor_data)


def test_constructor_rejects_invalid_blood_type(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["blood_type"] = "X+"

    with pytest.raises(ValueError, match="Invalid blood type"):
        Donor(**valid_donor_data)


def test_constructor_rejects_birth_date_today_or_in_future(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["birth_date"] = date.today()

    with pytest.raises(ValidationError, match="must be in the past"):
        Donor(**valid_donor_data)


@pytest.mark.parametrize("weight", [0, -1])
def test_constructor_rejects_non_positive_weight(
    valid_donor_data: dict[str, object], weight: int
) -> None:
    valid_donor_data["weight_kg"] = weight

    with pytest.raises(ValidationError, match="positive finite number"):
        Donor(**valid_donor_data)


@pytest.mark.parametrize("phone", ["5550100", "0123456789", "abcdefghijk"])
def test_constructor_rejects_invalid_phone_number(
    valid_donor_data: dict[str, object], phone: str
) -> None:
    valid_donor_data["phone"] = phone

    with pytest.raises(ValidationError, match="Egyptian mobile number"):
        Donor(**valid_donor_data)


def test_constructor_rejects_last_donation_today_or_in_future(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["last_donation"] = date.today()

    with pytest.raises(ValidationError, match="must be in the past"):
        Donor(**valid_donor_data)


def test_constructor_rejects_malformed_last_donation_date(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["last_donation"] = "15-01-2024"

    with pytest.raises(ValueError, match="Expected format: YYYY-MM-DD"):
        Donor(**valid_donor_data)


@pytest.mark.parametrize("donor_id", [True, 1.5, "7"])
def test_constructor_rejects_non_integer_id(
    valid_donor_data: dict[str, object], donor_id: object
) -> None:
    valid_donor_data["id"] = donor_id

    with pytest.raises(ValidationError, match="positive integer"):
        Donor(**valid_donor_data)


@pytest.mark.parametrize("weight", [True, float("nan"), float("inf"), "65"])
def test_constructor_rejects_non_finite_or_non_numeric_weight(
    valid_donor_data: dict[str, object], weight: object
) -> None:
    valid_donor_data["weight_kg"] = weight

    with pytest.raises(ValidationError, match="positive finite number"):
        Donor(**valid_donor_data)


@pytest.mark.parametrize(
    "phone",
    ["1012345678", "01012345678", "201012345678", "+201012345678"],
)
def test_constructor_accepts_supported_egyptian_phone_formats(
    valid_donor_data: dict[str, object], phone: str
) -> None:
    valid_donor_data["phone"] = phone

    assert Donor(**valid_donor_data).phone == phone


def test_name_setter_strips_surrounding_whitespace(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["name"] = "  Alex Smith  "

    assert Donor(**valid_donor_data).name == "Alex Smith"


def test_property_setters_validate_and_normalize_values(
    valid_donor_data: dict[str, object],
) -> None:
    donor = Donor(**valid_donor_data)

    donor.blood_type = BloodType.A_POSITIVE
    donor.weight_kg = 72
    donor.last_donation = "2024-02-01"

    assert donor.blood_type is BloodType.A_POSITIVE
    assert donor.weight_kg == 72.0
    assert isinstance(donor.weight_kg, float)
    assert donor.last_donation == date(2024, 2, 1)


def test_age_accounts_for_whether_birthday_has_passed() -> None:
    donor_data = {
        "id": 1,
        "name": "Alex Smith",
        "blood_type": BloodType.O_NEGATIVE,
        "birth_date": date(2008, 3, 2),
        "weight_kg": 65,
        "phone": "01012345678",
    }
    donor = Donor(**donor_data)

    assert donor.age(date(2026, 3, 1)) == 17
    assert donor.age(date(2026, 3, 2)) == 18


def test_days_since_last_donation_returns_elapsed_days(
    valid_donor_data: dict[str, object],
) -> None:
    donor = Donor(**valid_donor_data)

    assert donor.days_since_last_donation(date(2024, 4, 14)) == 90


def test_days_since_last_donation_is_none_for_first_time_donor(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["last_donation"] = None
    donor = Donor(**valid_donor_data)

    assert donor.days_since_last_donation(date(2026, 3, 1)) is None


def test_eligibility_accepts_exact_minimum_age_weight_and_interval() -> None:
    on_date = date(2026, 3, 1)
    donor = Donor(
        id=1,
        name="Alex Smith",
        blood_type="O-",
        birth_date=date(2008, 3, 1),
        weight_kg=50,
        phone="01012345678",
        last_donation=on_date - timedelta(days=90),
    )

    assert donor.ineligible_reasons(on_date) == []
    assert donor.is_eligible(on_date)
    donor.validate_can_donate(on_date)


def test_ineligible_reasons_report_all_failed_requirements() -> None:
    on_date = date(2026, 3, 1)
    donor = Donor(
        id=1,
        name="Alex Smith",
        blood_type="O-",
        birth_date=date(2008, 3, 2),
        weight_kg=49,
        phone="01012345678",
        last_donation=on_date - timedelta(days=89),
    )

    assert donor.ineligible_reasons(on_date) == [
        "LESS_AGE_IN_YEARS",
        "LESS_DONOR_WEIGHT_IN_KG",
        "MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS",
    ]
    assert not donor.is_eligible(on_date)

    with pytest.raises(ValidationError, match="LESS_AGE_IN_YEARS") as error:
        donor.validate_can_donate(on_date)
    assert "LESS_DONOR_WEIGHT_IN_KG" in str(error.value)
    assert "MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS" in str(error.value)
    assert error.value.field == "Donor"


def test_validate_fields_accepts_valid_data() -> None:
    assert Donor.validate_fields(
        {
            "id": 1,
            "name": "Alex Smith",
            "blood_type": "O-",
            "birth_date": "1990-04-12",
            "weight_kg": 65,
            "phone": "01012345678",
        }
    )


def test_validate_fields_returns_false_for_invalid_values() -> None:
    assert not Donor.validate_fields(
        {
            "id": 1,
            "name": "Alex Smith",
            "blood_type": "X+",
            "birth_date": "1990-04-12",
            "weight_kg": 65,
            "phone": "01012345678",
        }
    )


def test_validate_fields_reports_missing_required_fields() -> None:
    with pytest.raises(ValidationError, match="Missing required fields:"):
        Donor.validate_fields({"id": 1})


def test_from_dict_reports_missing_required_fields() -> None:
    with pytest.raises(ValidationError, match="Missing required fields:"):
        Donor.from_dict({"id": 1})


def test_from_dict_rejects_malformed_birth_date() -> None:
    with pytest.raises(ValueError, match="Expected format: YYYY-MM-DD"):
        Donor.from_dict(
            {
                "id": 1,
                "name": "Alex Smith",
                "blood_type": "O-",
                "birth_date": "12-04-1990",
                "weight_kg": 65,
                "phone": "01012345678",
            }
        )


def test_to_dict_serializes_values_and_round_trips(
    valid_donor_data: dict[str, object],
) -> None:
    donor = Donor(**valid_donor_data)

    serialized = donor.to_dict()

    assert serialized == {
        "id": 7,
        "name": "Alex Smith",
        "blood_type": "O-",
        "birth_date": "1990-04-12",
        "weight_kg": 65.5,
        "phone": "01012345678",
        "last_donation": "2024-01-15",
    }
    restored = Donor.from_dict(serialized)
    assert restored.to_dict() == serialized


def test_to_dict_serializes_first_time_donor(
    valid_donor_data: dict[str, object],
) -> None:
    valid_donor_data["last_donation"] = None
    donor = Donor(**valid_donor_data)

    assert donor.to_dict()["last_donation"] is None
