"""
Writer: Anas Ahmed Mohamed

BloodUnit domain model
"""

import re
from datetime import date, timedelta
from typing import Any

from ..core import (
    BloodType,
    Rules,
    ValidationError,
    parse_date,
    validate_blood_type,
)


class BloodUnit:
    BARCODE_PATTERN = re.compile(r"^U-\d{3}$")

    # ----------------------------------------------------------------
    # Initializes a BloodUnit instance
    # ----------------------------------------------------------------

    def __init__(
        self,
        id: int,
        barcode: str,
        donor_id: int,
        blood_type: BloodType | str,
        collected: date | str,
        expires: date | str | None = None,
        status: str = "available",
        request_id: int | None = None,
    ) -> None:
        self.id = id
        self.barcode = barcode
        self.donor_id = donor_id
        self.blood_type = (
            validate_blood_type(blood_type.value if isinstance(blood_type, BloodType) else blood_type)
        )
        self.collected = parse_date(collected) if isinstance(collected, str) else collected
        self.expires = (
            parse_date(expires)
            if isinstance(expires, str)
            else (expires or self.collected + timedelta(days=Rules.BLOOD_SHELF_LIFE_IN_DAYS.value))
        )
        self.status = status
        self.request_id = request_id
    
    # ----------------------------------------------------------------
    # a new BloodUnit with expiration set to collected + 35 days "R2"
    # ----------------------------------------------------------------

    @classmethod
    def new(
        cls,
        donor_id: int,
        blood_type: BloodType | str,
        collected: date | str,
        barcode: str | None = None,
        number: int | None = None,
    ) -> "BloodUnit":
        resolved_barcode = barcode or cls.make_barcode(number)
        if not cls.BARCODE_PATTERN.fullmatch(resolved_barcode):
            raise ValidationError("Invalid barcode format", "BloodUnit")

        collected_date = parse_date(collected) if isinstance(collected, str) else collected
        expires_date = collected_date + timedelta(days=Rules.BLOOD_SHELF_LIFE_IN_DAYS.value)

        return cls(
            id=None,
            barcode=resolved_barcode,
            donor_id=donor_id,
            blood_type=blood_type,
            collected=collected_date,
            expires=expires_date,
            status="available",
            request_id=None,
        )

    # ----------------------------------------------------------------
    # Returns remaining days until expiration from today
    # ---------------------------------------------------------------- 
    def days_left(self, today: date | None = None) -> int:
        remaining_days = date.today()
        return (self.expires - remaining_days).days

    # ----------------------------------------------------------------
    # Returns True if the unit is expired from today
    # ----------------------------------------------------------------

    def is_expired(self, today: date | None = None) -> bool:
        remaining_days = date.today()
        return self.status == "expired" or self.expires < remaining_days

    # ----------------------------------------------------------------
    # Returns True if the unit expires within 3 days or less without being expired
    # ----------------------------------------------------------------

    def is_expiring_soon(self, today: date | None = None, days: int = 3) -> bool:
        remaining_days = date.today()
        if self.is_expired(remaining_days):
            return False
        return 0 <= self.days_left(remaining_days) <= days

    # ----------------------------------------------------------------
    # Creates a BloodUnit instance from a dictionary
    # ---------------------------------------------------------------- 

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BloodUnit":
        return cls(
            id=data.get("id"),
            barcode=data["barcode"],
            donor_id=data["donor_id"],
            blood_type=data["blood_type"],
            collected=data["collected"],
            expires=data.get("expires"),
            status=data.get("status", "available"),
            request_id=data.get("request_id"),
        )
    
    # ----------------------------------------------------------------
    # Converts the BloodUnit instance into a dictionary
    # ----------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "barcode": self.barcode,
            "donor_id": self.donor_id,
            "blood_type": self.blood_type.value.isoformat(),
            "collected": self.collected.isoformat(),
            "expires": self.expires.isoformat(),
            "status": self.status,
            "request_id": self.request_id,
        }

    # ----------------------------------------------------------------
    # A three-digit barcode starting with 'U-' ex : U-044
    # ----------------------------------------------------------------

    @staticmethod
    def make_barcode(number: int) -> str:
        if not isinstance(number, int) or isinstance(number, bool) or number <= 0 or number >= 999:
            raise ValidationError("Invalid unit number", "BloodUnit")
        return f"U-{number:03d}"