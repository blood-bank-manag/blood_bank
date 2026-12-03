from datetime import date

import pytest

from src.core import (
    BloodType,
    BloodUnitStatus,
    RequestStatus,
    Rules,
    UserRole,
    ValidationError,
    parse_date,
    validate_blood_type,
)


def test_blood_type_values() -> None:
    assert len(BloodType) == 8
    assert BloodType.A_POSITIVE.value == "A+"


def test_status_and_role_values() -> None:
    assert RequestStatus.PENDING.value == "pending"
    assert BloodUnitStatus.AVAILABLE.value == "available"
    assert UserRole.LAB_TECHNICIAN.value == "lab technician"


@pytest.mark.parametrize(
    ("rule", "value"),
    [
        (Rules.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS, 90),
        (Rules.LESS_AGE_IN_YEARS, 18),
        (Rules.MAX_AGE_IN_YEARS, 65),
        (Rules.BLOOD_SHELF_LIFE_IN_DAYS, 35),
        (Rules.LESS_DONOR_WEIGHT_IN_KG, 50),
        (Rules.LOW_STOCK_THRESHOLD, 5),
        (Rules.EXPIRATION_WARNING_PERIOD_IN_DAYS, 3),
    ],
)
def test_rule_values(rule: Rules, value: int) -> None:
    assert rule.value == value


@pytest.mark.parametrize(
    ("rule", "message"),
    [
        (
            Rules.MAX_AGE_IN_YEARS,
            "Age is above the maximum allowed (65 years)",
        ),
        (
            Rules.LESS_AGE_IN_YEARS,
            "Age is below the minimum required (18 years)",
        ),
        (
            Rules.LESS_DONOR_WEIGHT_IN_KG,
            "Weight is below the minimum required (50 kg)",
        ),
        (
            Rules.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS,
            "Time interval between donations is less than the minimum required (90 days)",
        ),
        (
            Rules.BLOOD_SHELF_LIFE_IN_DAYS,
            "Blood shelf life is less than the minimum required (35 days)",
        ),
        (
            Rules.LOW_STOCK_THRESHOLD,
            "Stock level is below the minimum required (5 units)",
        ),
        (
            Rules.EXPIRATION_WARNING_PERIOD_IN_DAYS,
            "Expiration warning period is less than the minimum required (3 days)",
        ),
    ],
)
def test_rules_to_str(rule: Rules, message: str) -> None:
    assert Rules.to_str(rule) == message


def test_readable_enum_name() -> None:
    assert BloodType.O_NEGATIVE.readable_name() == "O Negative"


def test_parse_date() -> None:
    assert parse_date("2027-10-30") == date(2027, 10, 30)


@pytest.mark.parametrize("date_string", ["30-10-2027", "20261120", ""])
def test_parse_date_rejects_invalid_formats(date_string: str) -> None:
    with pytest.raises(ValidationError, match="Invalid date format"):
        parse_date(date_string)


def test_validate_blood_type() -> None:
    assert validate_blood_type("AB+") is BloodType.AB_POSITIVE


@pytest.mark.parametrize("blood_type", ["X+", "", "AB"])
def test_validate_blood_type_rejects_invalid_values(blood_type: str) -> None:
    with pytest.raises(ValidationError, match="Invalid blood type"):
        validate_blood_type(blood_type)
