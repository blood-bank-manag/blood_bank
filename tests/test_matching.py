from datetime import date, timedelta

import pytest

from src.core import BloodUnitStatus
from src.models import BloodUnit, Request
from src.services.matching_service import match_request_to_units


def make_request(
    *,
    units: int = 2,
    issued_count: int = 0,
    blood_type: str = "O+",
) -> Request:
    return Request(
        id=1,
        hospital="Cairo Hospital",
        blood_type=blood_type,
        units=units,
        urgent=False,
        status="pending",
        created_at=date.today(),
        issued_count=issued_count,
    )


def make_unit(
    unit_id: int,
    blood_type: str,
    *,
    expires: date,
    status: BloodUnitStatus = BloodUnitStatus.AVAILABLE,
) -> BloodUnit:
    return BloodUnit(
        id=unit_id,
        barcode=f"U-{unit_id:03d}",
        donor_id=unit_id,
        blood_type=blood_type,
        collected=date.today() - timedelta(days=10),
        expires=expires,
        status=status,
    )


def test_match_request_returns_compatible_units_in_fefo_order() -> None:
    request = make_request(units=2)
    later_o_positive = make_unit(
        102,
        "O+",
        expires=date.today() + timedelta(days=15),
    )
    earlier_o_negative = make_unit(
        101,
        "O-",
        expires=date.today() + timedelta(days=5),
    )
    incompatible_a_positive = make_unit(
        103,
        "A+",
        expires=date.today() + timedelta(days=3),
    )

    matched = match_request_to_units(
        request,
        [later_o_positive, incompatible_a_positive, earlier_o_negative],
    )

    assert matched == [earlier_o_negative, later_o_positive]


def test_match_request_limits_results_to_remaining_units() -> None:
    request = make_request(units=3, issued_count=1)
    units = [
        make_unit(
            unit_id,
            "O-",
            expires=date.today() + timedelta(days=unit_id),
        )
        for unit_id in range(101, 105)
    ]

    matched = match_request_to_units(request, units)

    assert matched == units[:2]


def test_match_request_returns_empty_list_when_request_is_complete() -> None:
    request = make_request(units=2, issued_count=2)

    assert match_request_to_units(request, []) == []


def test_match_request_excludes_expired_issued_and_incompatible_units() -> None:
    request = make_request(units=2)
    expired = make_unit(
        101,
        "O-",
        expires=date.today() - timedelta(days=1),
    )
    issued = make_unit(
        102,
        "O-",
        expires=date.today() + timedelta(days=10),
        status=BloodUnitStatus.ISSUED,
    )
    incompatible = make_unit(
        103,
        "A+",
        expires=date.today() + timedelta(days=10),
    )
    valid = make_unit(
        104,
        "O-",
        expires=date.today() + timedelta(days=10),
    )

    matched = match_request_to_units(
        request,
        [expired, issued, incompatible, valid],
    )

    assert matched == [valid]


@pytest.mark.parametrize(
    "available_units",
    [None, (), "not-a-list"],
)
def test_match_request_rejects_invalid_available_units(
    available_units: object,
) -> None:
    with pytest.raises((TypeError, ValueError)):
        match_request_to_units(make_request(), available_units)


def test_match_request_rejects_non_request() -> None:
    with pytest.raises(TypeError, match="request must be a Request instance"):
        match_request_to_units(object(), [])


def test_match_request_rejects_non_blood_unit_entries() -> None:
    with pytest.raises(
        TypeError,
        match="available_units must contain only BloodUnit instances",
    ):
        match_request_to_units(make_request(), [object()])