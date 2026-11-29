"""User-facing message templates, grouped by display severity."""

from enum import Enum


class MessageTemplate(str, Enum):
    def render(self, **values: object) -> str:
        return self.value.format(**values)

    def __str__(self) -> str:
        return self.value


class ErrorMessage(MessageTemplate):
    DONATED_LESS_THAN_90_DAYS_AGO = "Donated less than 90 days ago"
    DONOR_NOT_ELIGIBLE = "Donor not eligible"
    BARCODE_EXISTS = "Barcode exists"
    FIELD_REQUIRED = "{field} is required"
    INVALID_BLOOD_TYPE = "Invalid blood type"
    DATE_FORMAT = "Date must be YYYY-MM-DD"
    DATE_IN_FUTURE = "Date cannot be in the future"
    POSITIVE_NUMBER_REQUIRED = "{field} must be a positive number"
    BLOOD_TYPE_MISMATCH = "Blood type does not match donor record"
    DONOR_NOT_FOUND = "Donor not found"
    REQUEST_NOT_FOUND = "Request not found"
    REQUEST_NOT_PENDING = "Request is not pending"
    DONOR_HAS_BLOOD_UNITS = "Donor has blood units and cannot be deleted"
    PHONE_ALREADY_REGISTERED = "Phone number already registered"
    NO_COMPATIBLE_UNITS = "No compatible units available"


class WarningMessage(MessageTemplate):
    CRITICAL_STOCK = "Critical stock: {blood_type} has {count} unit(s) left"
    UNITS_EXPIRING = "{count} unit(s) expire in {days}d or less"
    PARTIAL_ISSUE = "Issued {issued} of {needed} units. Request stays pending"


class InfoMessage(MessageTemplate):
    OLDEST_UNIT_ISSUED = "Oldest unit issued (*)"
    MARKED_URGENT = "Marked urgent (*)"
    DONATION_RECORDED = "Donation recorded: unit {barcode}, expires {expires}"
    DONOR_REGISTERED = "Donor registered (ID {donor_id})"
    REQUEST_CREATED = "Request #{request_id} created"
    REQUEST_FULFILLED = "Request #{request_id} fulfilled"
    EXPIRED_UNITS_REMOVED = "{count} expired unit(s) removed"
    STOCK_EXPORTED = "Stock exported to {path}"
    DONOR_ELIGIBILITY = "Eligible: {days} days since last"


def error_message(message: ErrorMessage, **values: object) -> str:
    """Render an error message enum member."""
    return message.render(**values)


def warning_message(message: WarningMessage, **values: object) -> str:
    """Render a warning message enum member."""
    return message.render(**values)


def info_message(message: InfoMessage, **values: object) -> str:
    """Render an info message enum member."""
    return message.render(**values)


def field_required(field: str) -> str:
    return error_message(ErrorMessage.FIELD_REQUIRED, field=field)


def positive_number_required(field: str) -> str:
    return error_message(ErrorMessage.POSITIVE_NUMBER_REQUIRED, field=field)


__all__ = [
    "ErrorMessage",
    "InfoMessage",
    "MessageTemplate",
    "WarningMessage",
    "error_message",
    "field_required",
    "info_message",
    "positive_number_required",
    "warning_message",
]


if __name__ == "__main__":
    print(error_message(ErrorMessage.DONATED_LESS_THAN_90_DAYS_AGO))
    print(warning_message(WarningMessage.CRITICAL_STOCK, blood_type="A+", count=4))
    print(
        info_message(
            InfoMessage.DONATION_RECORDED,
            barcode="123456",
            expires="2024-12-31",
        )
    )
