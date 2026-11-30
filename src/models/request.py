"""
Writer: Moaaz Sabry

Blood Bank Request Model Module.

This module defines the Request class to manage hospital blood requests, 
tracking required units, urgency status, and fulfillment progress, 
along with validation utilities for input fields.

"""
from src.core.constants import STATUS_PENDING, validate_blood_type
from src.core.exceptions import ValidationError
from src.core.messages import (
    ERR_FIELD_POSITIVE,
    ERR_FIELD_REQUIRED,
)


class Request:
    def __init__(self, id, hospital, blood_type, units, urgent=0, status=STATUS_PENDING, created_at=None, issued_count=0):
        self.id = id
        self.hospital = hospital
        self.blood_type = blood_type
        self.units = units
        self.urgent = urgent
        self.status = status
        self.created_at = created_at
        self.issued_count = issued_count

    def is_pending(self):
        return self.status == STATUS_PENDING

    def remaining(self):
        return max(0, self.units - self.issued_count)

    def is_complete(self):
        return self.remaining() == 0

    def to_dict(self):
        return {
            "id": self.id,
            "hospital": self.hospital,
            "blood_type": self.blood_type,
            "units": self.units,
            "urgent": self.urgent,
            "status": self.status,
            "created_at": self.created_at,
            "issued_count": self.issued_count,
            "remaining": self.remaining(),
        }


def request_from_dict(data):
    """Create and return a Request instance from a dictionary."""
    return Request(
        id=data.get("id"),
        hospital=data["hospital"],
        blood_type=data["blood_type"],
        units=int(data["units"]),
        urgent=int(data.get("urgent", 0)),
        status=data.get("status", STATUS_PENDING),
        created_at=data.get("created_at"),
        issued_count=int(data.get("issued_count", 0)),
    )


def validate_request_fields(hospital, blood_type, units):
    """Validate request input fields and raise ValidationError if invalid."""
    if not hospital or not str(hospital).strip():
        raise ValidationError(ERR_FIELD_REQUIRED.format(field="Hospital"), field="hospital")

    validate_blood_type(blood_type)

    try:
        units = int(units)
    except (ValueError, TypeError):
        raise ValidationError(ERR_FIELD_POSITIVE.format(field="Units"), field="units")

    if units < 1 or units > 20:
        raise ValidationError(ERR_FIELD_POSITIVE.format(field="Units"), field="units")