
"""
Writer: Moaaz Sabry
Writer: Ayman Mohammed

Blood Bank Request Model.
"""

from datetime import date
from typing import Any

from src.core import (
    BloodType,
    ErrorMessage,
    RequestStatus,
    ValidationError,
    error_message,
    parse_date,
    validate_blood_type,
)


class Request:
    def __init__(
        self,
        id: int,
        hospital: str,
        blood_type: str | BloodType,
        units: int,
        urgent: bool,
        status: RequestStatus | str,
        created_at: date | str,
        issued_count: int,
    ) -> None:
        self.id = id
        self.hospital = hospital
        self.blood_type = blood_type
        self.units = units
        self.urgent = urgent
        self.status = status
        self.created_at = created_at
        self.issued_count = issued_count

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValidationError(
                error_message(ErrorMessage.FIELD_REQUIRED, field="id"),
                field="Request",
            )
        self._id = value

    @property
    def hospital(self) -> str:
        return self._hospital

    @hospital.setter
    def hospital(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(
                error_message(ErrorMessage.FIELD_REQUIRED, field="hospital"),
                field="Request",
            )
        self._hospital = value.strip()

    @property
    def blood_type(self) -> BloodType:
        return self._blood_type

    @blood_type.setter
    def blood_type(self, value: str | BloodType) -> None:
        if isinstance(value, str):
            self._blood_type = validate_blood_type(value)
            return
        if not isinstance(value, BloodType):
            raise ValidationError(
                error_message(ErrorMessage.INVALID_BLOOD_TYPE),
                field="Request",
            )
        self._blood_type = value
    @property
    def units(self) -> int:
        return self._units

    @units.setter
    def units(self, value: int) -> None:
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value <= 0
        ):
            raise ValidationError(
                error_message(ErrorMessage.POSITIVE_NUMBER_REQUIRED, field="units"),
                field="Request",
            )
        self._units = value

    @property
    def urgent(self) -> bool:
        return self._urgent

    @urgent.setter
    def urgent(self, value: bool) -> None:
        if not isinstance(value, bool):
            raise ValidationError(
                "urgent must be a boolean.",
                field="Request",
            )
        self._urgent = value

    @property
    def status(self) -> RequestStatus:
        return self._status

    @status.setter
    def status(self, value: RequestStatus | str) -> None:
        try:
            self._status = (
                value if isinstance(value, RequestStatus)
                else RequestStatus(value)
            )
        except (ValueError, TypeError):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="status"),
                field="Request",
            ) from None

    @property
    def created_at(self) -> date:
        return self._created_at

    @created_at.setter
    def created_at(self, value: date | str) -> None:
        try:
            parsed = parse_date(value) if isinstance(value, str) else value

            if not isinstance(parsed, date):
                raise TypeError

            self._created_at = parsed

        except (ValueError, TypeError):
            raise ValidationError(
                error_message(ErrorMessage.DATE_FORMAT, field="created_at"),
                field="Request",
            ) from None

    @property
    def issued_count(self) -> int:
        return self._issued_count

    @issued_count.setter
    def issued_count(self, value: int) -> None:
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value < 0
            or value > self.units
        ):
            raise ValidationError(
                error_message(
                    ErrorMessage.POSITIVE_NUMBER_REQUIRED,
                    field="issued_count",
                ),
                field="Request",
            )
        self._issued_count = value

    def is_pending(self) -> bool:
        return self.status == RequestStatus.PENDING

    def remaining(self) -> int:
        return self.units - self.issued_count

    def is_complete(self) -> bool:
        return self.remaining() == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "hospital": self.hospital,
            "blood_type": self.blood_type.value,
            "units": self.units,
            "urgent": self.urgent,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "issued_count": self.issued_count,
            "remaining": self.remaining(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Request:
        required = {
            "id",
            "hospital",
            "blood_type",
            "units",
            "urgent",
            "status",
            "created_at",
            "issued_count",
        }

        if not isinstance(data, dict):
            raise ValidationError("Expected a dictionary.", "Request")

        missing = required - data.keys()

        if missing:
            raise ValidationError(
                f"Missing required fields: {', '.join(sorted(missing))}",
                "Request",
            )

        return cls(
            id=data["id"],
            hospital=data["hospital"],
            blood_type=data["blood_type"],
            units=data["units"],
            urgent=data["urgent"],
            status=data["status"],
            created_at=data["created_at"],
            issued_count=data["issued_count"],
        )

    @classmethod
    def validate_request_fields(cls, data: dict[str, Any]) -> bool:
        try:
            cls.from_dict(data)
        except (ValidationError, ValueError, TypeError):
            return False

        return True
