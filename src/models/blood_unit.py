
"""
Writer: Anas Ahmed Mohamed
Writer: Ayman Mohamed

BloodUnit domain model.
"""

import re
from datetime import date, timedelta
from typing import Any

from core.messages import ErrorMessage

from ..core import (
    BloodType,
    BloodUnitStatus,
    Rules,
    ValidationError,
    error_message,
    parse_date,
    validate_blood_type,
)


class BloodUnit:
    BARCODE_PATTERN = re.compile(r"U-\d{3}")

    def __init__(
        self,
        id: int,
        barcode: str,
        donor_id: int,
        blood_type: BloodType | str,
        collected: date | str,
        expires: date | str,
        status: BloodUnitStatus,
        request_id: int | None = None,
    ) -> None:
        self.id = id
        self.barcode = barcode
        self.donor_id = donor_id
        self.blood_type = blood_type
        self.collected = collected
        self.expires = expires
        self.status = status
        self.request_id = request_id
        self.update_status()

    # ------------------------------------------------------------
    # ID
    # ------------------------------------------------------------

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="id"),
                field="BloodUnit",
            )

        self._id = value

    # ------------------------------------------------------------
    # Barcode
    # ------------------------------------------------------------

    @property
    def barcode(self) -> str:
        return self._barcode

    @barcode.setter
    def barcode(self, value: str) -> None:
        if (
            not isinstance(value, str)
            or not self.BARCODE_PATTERN.fullmatch(value)
        ):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="barcode")
                + " Must be in the format 'U-XXX'.",
                field="BloodUnit",
            )

        self._barcode = value
        

    # ------------------------------------------------------------
    # Donor ID
    # ------------------------------------------------------------

    @property
    def donor_id(self) -> int:
        return self._donor_id

    @donor_id.setter
    def donor_id(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="donor_id"),
                field="BloodUnit",
            )

        self._donor_id = value

    # ------------------------------------------------------------
    # Blood Type
    # ------------------------------------------------------------

    @property
    def blood_type(self) -> BloodType:
        return self._blood_type

    @blood_type.setter
    def blood_type(self, value: BloodType | str) -> None:
        if isinstance(value, str):
            value = validate_blood_type(value)

        if not isinstance(value, BloodType):
            raise ValidationError(
                error_message(ErrorMessage.INVALID_BLOOD_TYPE),
                field="BloodUnit",
            )

        self._blood_type = value

    # ------------------------------------------------------------
    # Collection Date
    # ------------------------------------------------------------

    @property
    def collected(self) -> date:
        return self._collected

    @collected.setter
    def collected(self, value: date | str) -> None:
        if isinstance(value, str):
            value = parse_date(value)

        if not isinstance(value, date):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="collected"),
                field="BloodUnit",
            )
        if value > date.today():
            raise ValidationError(
                error_message(ErrorMessage.DATE_IN_FUTURE),
                field="BloodUnit.collected",
            )

        self._collected = value

    # ------------------------------------------------------------
    # Expiration Date
    # ------------------------------------------------------------

    @property
    def expires(self) -> date:
        return self._expires

    @expires.setter
    def expires(self, value: date | str) -> None:
        if isinstance(value, str):
            value = parse_date(value)

        if not isinstance(value, date):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="expires"),
                field="BloodUnit",
            )

        if hasattr(self, "_collected") and value <= self.collected:
            raise ValidationError(
                "Expiration date must be after collection date.",
                field="BloodUnit",
            )

        self._expires = value

    # ------------------------------------------------------------
    # Status
    # ------------------------------------------------------------

    @property
    def status(self) -> BloodUnitStatus:
        return self._status

    @status.setter
    def status(self, value: BloodUnitStatus | str) -> None:
        if isinstance(value, str):
            try:
                value = BloodUnitStatus(value)
            except ValueError:
                raise ValidationError(
                    error_message(ErrorMessage.BAD_VALUE, field="status"),
                    field="BloodUnit",
                ) from None

        if not isinstance(value, BloodUnitStatus):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="status"),
                field="BloodUnit",
            )

        self._status = value

    # ------------------------------------------------------------
    # Request ID
    # ------------------------------------------------------------

    @property
    def request_id(self) -> int | None:
        return self._request_id

    @request_id.setter
    def request_id(self, value: int | None) -> None:
        if value is not None and (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value <= 0
        ):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="request_id"),
                field="BloodUnit",
            )

        self._request_id = value

    # ------------------------------------------------------------
    # Expiration Logic
    # ------------------------------------------------------------

    def days_left(self) -> int:
        """Return the number of days remaining until expiration."""
        return (self.expires - date.today()).days

    @property
    def is_expired(self) -> bool:
        """Check whether the unit has expired."""
        return date.today() > self.expires

    def is_expiring_soon(self) -> bool:
        """Check whether the unit expires within the warning period."""
        return (
            not self.is_expired
            and 0 <= self.days_left()
            <= Rules.EXPIRATION_WARNING_PERIOD_IN_DAYS.value
        )

    def update_status(self) -> None:
        """Update the unit status if it has expired."""
        if self.is_expired:
            self.status = BloodUnitStatus.EXPIRED

    # ------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BloodUnit:
        if not isinstance(data, dict):
            raise ValidationError(
                "Expected a dictionary.",
                field="BloodUnit",
            )

        required = {
            "id",
            "barcode",
            "donor_id",
            "blood_type",
            "collected",
            "expires",
            "status",
            "request_id",
        }

        missing = required - data.keys()

        if missing:
            raise ValidationError(
                f"Missing required fields: {', '.join(sorted(missing))}",
                field="BloodUnit",
            )

        try:
            return cls(
                id=data["id"],
                barcode=data["barcode"],
                donor_id=data["donor_id"],
                blood_type=data["blood_type"],
                collected=data["collected"],
                expires=data["expires"],
                status=data["status"],
                request_id=data["request_id"],
            )

        except (ValueError, TypeError) as exc:
            raise ValidationError(
                str(exc),
                field="BloodUnit",
            ) from exc

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "barcode": self.barcode,
            "donor_id": self.donor_id,
            "blood_type": self.blood_type.value,
            "collected": self.collected.isoformat(),
            "expires": self.expires.isoformat(),
            "status": self.status.value,
            "request_id": self.request_id,
        }

    # ------------------------------------------------------------
    # Barcode Generator
    # ------------------------------------------------------------

    @classmethod
    def make_barcode(cls, number: int) -> str:
        if (
            isinstance(number, bool)
            or not isinstance(number, int)
            or not 1 <= number <= 999
        ):
            raise ValidationError(
                "Invalid unit number. Expected a number between 1 and 999.",
                field="BloodUnit",
            )

        return f"U-{number:03d}"
    @classmethod
    def create_new(
        cls,
        id: int,
        barcode: str,
        donor_id: int,
        blood_type: BloodType | str,
        collected: date | str,
    ) -> BloodUnit:

        if isinstance(collected, str):
            collected = parse_date(collected)

        if not isinstance(collected, date):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="collected"),
                field="BloodUnit",
            )

        expires = collected + timedelta(
            days=Rules.BLOOD_SHELF_LIFE_IN_DAYS.value
        )

        return cls(
            id=id,
            barcode=barcode,
            donor_id=donor_id,
            blood_type=blood_type,
            collected=collected,
            expires=expires,
            status=BloodUnitStatus.AVAILABLE,
        )