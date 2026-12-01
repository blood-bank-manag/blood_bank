"""
Writer: Moaaz Sabry

Blood Bank Request Model Module.

This module defines the Request class to manage hospital blood requests, 
tracking required units, urgency status, and fulfillment progress, 
along with validation utilities for input fields.

"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Optional

from core.constants import (
    RequestStatus,
    validate_blood_type,
)
from core.exceptions import ValidationError
from core.messages import (
    ErrorMessage,
    error_message,
)


@dataclass
class Request:
    id: Optional[int]
    hospital: str
    blood_type: str
    units: int
    urgent: int = 0
    status: str = RequestStatus.PENDING.value
    created_at: Optional[str] = None
    issued_count: int = 0

    @property
    def remaining(self) -> int:
        return max(0, self.units - self.issued_count)

    @property
    def is_complete(self) -> bool:
        return self.remaining == 0

    def is_pending(self) -> bool:
        return self.status == RequestStatus.PENDING.value

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "hospital": self.hospital,
            "blood_type": self.blood_type,
            "units": self.units,
            "urgent": self.urgent,
            "status": self.status,
            "created_at": self.created_at,
            "issued_count": self.issued_count,
            "remaining": self.remaining,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Request:
        return cls(
            id=data.get("id"),
            hospital=data["hospital"],
            blood_type=data["blood_type"],
            units=int(data["units"]),
            urgent=int(data.get("urgent", 0)),
            status=data.get("status", RequestStatus.PENDING.value),
            created_at=data.get("created_at"),
            issued_count=int(data.get("issued_count", 0)),
        )

    @staticmethod
    def validate_fields(hospital: Any, blood_type: Any, units: Any) -> None:
        if not hospital or not str(hospital).strip():
            raise ValidationError(
                error_message(ErrorMessage.FIELD_REQUIRED, field="Hospital"),
                field="hospital",
            )

        if not blood_type or not str(blood_type).strip():
            raise ValidationError(
                error_message(ErrorMessage.FIELD_REQUIRED, field="Blood type"),
                field="blood_type",
            )
        # استخدام دالة أيمن validate_blood_type
        validate_blood_type(str(blood_type).strip())

        if units is None or isinstance(units, bool):
            raise ValidationError(
                error_message(ErrorMessage.POSITIVE_NUMBER_REQUIRED, field="Units"),
                field="units",
            )
        try:
            units_int = int(units)
        except (ValueError, TypeError):
            raise ValidationError(
                error_message(ErrorMessage.POSITIVE_NUMBER_REQUIRED, field="Units"),
                field="units",
            )

        if units_int < 1 or units_int > 20 or str(units).strip() != str(units_int):
            raise ValidationError(
                error_message(ErrorMessage.POSITIVE_NUMBER_REQUIRED, field="Units"),
                field="units",
            )