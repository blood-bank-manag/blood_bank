"""
Writer: Moaaz Sabry
Writer: Ayman Mohammed

Blood Bank Request Model.
"""

from datetime import date
from typing import Any

from ..core import (
    BloodType,
    ErrorMessage,
    RequestStatus,
    ValidationError,
    error_message,
    parse_date,
    validate_blood_type,
)


class Request:
    """Represents a hospital request for blood units.

    A Request tracks what blood type is needed, how many units,
    whether it's urgent, and the current status of fulfillment.
    Requests flow through states: pending -> fulfilled or cancelled.

    Each request is associated with a hospital and has a creation date.
    The request tracks how many units have been issued and how many
    are still needed (remaining).
    """

    # ------------------------------------------------------------
    # Constructor
    # ------------------------------------------------------------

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
        """Initialize a new blood bank request.

        Args:
            id: Unique positive integer ID for this request
            hospital: Name of the hospital making the request
            blood_type: ABO/RhD blood type needed (e.g., 'A+', 'O-')
            units: Number of units requested (must be positive)
            urgent: True if this is an emergency request
            status: Current status (pending, fulfilled, or cancelled)
            created_at: Date the request was created
            issued_count: Number of units already issued to this request
        """
        self.id = id
        self.hospital = hospital
        self.blood_type = blood_type
        self.units = units
        self.urgent = urgent
        self.status = status
        self.created_at = created_at
        self.issued_count = issued_count

    # ------------------------------------------------------------
    # ID Property
    # ------------------------------------------------------------

    @property
    def id(self) -> int:
        """Unique positive integer ID for this request."""
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        """Set the request ID, must be a positive integer.

        Validation ensures:
        - Not a boolean (True/False are technically integers in Python)
        - Actually an integer type
        - Greater than zero

        Raises:
            ValidationError: With a descriptive message if validation fails
        """
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValidationError(
                error_message(ErrorMessage.FIELD_REQUIRED, field="id"),
                field="Request",
            )

        self._id = value

    # ------------------------------------------------------------
    # Hospital Property
    # ------------------------------------------------------------

    @property
    def hospital(self) -> str:
        """Name of the hospital making this request."""
        return self._hospital

    @hospital.setter
    def hospital(self, value: str) -> None:
        """Set the hospital name, trimming whitespace.

        Validation:
        - Must be a string
        - Cannot be empty or whitespace-only after stripping
        - Whitespace is automatically stripped from both ends

        The strip() ensures that "  City Hospital  " becomes "City Hospital",
        preventing accidental empty requests from whitespace-only strings.
        """
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(
                error_message(ErrorMessage.FIELD_REQUIRED, field="hospital"),
                field="Request",
            )
        self._hospital = value.strip()

    # ------------------------------------------------------------
    # Blood Type Property
    # ------------------------------------------------------------

    @property
    def blood_type(self) -> BloodType:
        """The ABO/RhD blood type needed for this request."""
        return self._blood_type

    @blood_type.setter
    def blood_type(self, value: str | BloodType) -> None:
        """Set the blood type, accepting string or BloodType enum.

        If a string is provided, it's validated and converted to the
        BloodType enum. Valid blood types are: A+, A-, B+, B-, AB+, AB-, O+, O-.

        If the string isn't a valid blood type, a ValidationError is raised
        listing all acceptable options.
        """
        if isinstance(value, str):
            self._blood_type = validate_blood_type(value)
            return
        if not isinstance(value, BloodType):
            raise ValidationError(
                error_message(ErrorMessage.INVALID_BLOOD_TYPE),
                field="Request",
            )
        self._blood_type = value

    # ------------------------------------------------------------
    # Units Property
    # ------------------------------------------------------------

    @property
    def units(self) -> int:
        """Total number of units requested."""
        return self._units

    @units.setter
    def units(self, value: int) -> None:
        """Set the total number of units requested.

        Validation ensures:
        - Not a boolean
        - Actually an integer type
        - Greater than zero (you can't request 0 or negative units)

        The error message uses POSITIVE_NUMBER_REQUIRED from core messages
        to maintain consistency across the application.
        """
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

    # ------------------------------------------------------------
    # Urgent Property
    # ------------------------------------------------------------

    @property
    def urgent(self) -> bool:
        """True if this is an emergency/request that needs priority handling."""
        return self._urgent

    @urgent.setter
    def urgent(self, value: bool) -> None:
        """Set whether this request is urgent.

        Validation:
        - Must be a actual boolean (True or False)
        - Booleans are strict: you can't set it to 1, "yes", etc.

        Urgent requests typically get priority in the matching process
        for available blood units.
        """
        if not isinstance(value, bool):
            raise ValidationError(
                "urgent must be a boolean.",
                field="Request",
            )
        self._urgent = value

    # ------------------------------------------------------------
    # Status Property
    # ------------------------------------------------------------

    @property
    def status(self) -> RequestStatus:
        """Current status of this request."""
        return self._status

    @status.setter
    def status(self, value: RequestStatus | str) -> None:
        """Set the request status, accepting enum or string.

        Validation tries to convert the value to a RequestStatus enum.
        If it's already an enum, it's used directly. If it's a string,
        it attempts RequestStatus(string) conversion.

        The three possible statuses are:
        - PENDING: Request is active, waiting for units to be matched
        - FULFILLED: All requested units have been issued
        - CANCELLED: Request has been cancelled (was REJECTED before rename)

        Raises:
            ValidationError: If the string doesn't match a valid status
        """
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

    # ------------------------------------------------------------
    # Created At Property
    # ------------------------------------------------------------

    @property
    def created_at(self) -> date:
        """The date this request was created."""
        return self._created_at

    @created_at.setter
    def created_at(self, value: date | str) -> None:
        """Set the creation date, parsing from string if needed.

        Validation:
        - If a string is provided, it's parsed using YYYY-MM-DD format
        - The result must be a valid date object
        - Uses the central parse_date function for consistent date handling

        This ensures all requests use the same date format throughout the system.
        """
        try:
            parsed = parse_date(value) if isinstance(value, str) else value
            self._created_at = parsed

        except (ValueError, TypeError):
            raise ValidationError(
                error_message(ErrorMessage.DATE_FORMAT, field="created_at"),
                field="Request",
            ) from None

    # ------------------------------------------------------------
    # Issued Count Property
    # ------------------------------------------------------------

    @property
    def issued_count(self) -> int:
        """Number of units already issued to this request."""
        return self._issued_count

    @issued_count.setter
    def issued_count(self, value: int) -> None:
        """Set the number of units issued, with validation.

        Validation ensures:
        - Not a boolean
        - Actually an integer type
        - Not negative (can't issue negative units)
        - Not more than the total units requested (can't issue more than asked)

        The constraint `value > self.units` prevents issuing more units
        than were requested, which would be a data error.
        """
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

    # ------------------------------------------------------------
    # Status Check Methods
    # ------------------------------------------------------------

    def is_pending(self) -> bool:
        """Check if this request is still pending (not yet fulfilled).

        Returns:
            True if the status is PENDING, False if fulfilled or cancelled
        """
        return self.status == RequestStatus.PENDING

    def remaining(self) -> int:
        """Calculate how many units are still needed.

        Returns the difference between total units requested and units
        already issued. This can be 0 (if all issued) or positive (if
        more units are needed).

        Returns:
            Number of units still needed (units - issued_count)
        """
        return self.units - self.issued_count

    def is_complete(self) -> bool:
        """Check if all requested units have been issued.

        Returns:
            True if remaining() == 0 (all units issued), False otherwise
        """
        return self.remaining() == 0

    # ------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Convert this Request to a dictionary for serialization.

        Useful for:
        - Saving to database
        - Exporting to JSON
        - Transmitting over API

        Converts dates to ISO format strings and enums to their values.
        Also includes the calculated 'remaining' units for convenience.
        """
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

    # ------------------------------------------------------------
    # Dictionary Constructor
    # ------------------------------------------------------------

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Request:
        """Create a Request from a dictionary (e.g., from database or JSON).

        Validation:
        - Input must be a dictionary
        - All required fields must be present: id, hospital, blood_type,
          units, urgent, status, created_at, issued_count
        - If any required field is missing, a ValidationError lists them
        - The created Request is constructed with all the dictionary data

        Required fields are:
        - id: request ID
        - hospital: hospital name
        - blood_type: needed blood type
        - units: number of units requested
        - urgent: whether it's an emergency
        - status: current request status
        - created_at: date the request was created
        - issued_count: units already issued

        Raises:
            ValidationError: If input isn't a dict or required fields are missing
        """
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

    # ------------------------------------------------------------
    # Field Validation
    # ------------------------------------------------------------

    @classmethod
    def validate_request_fields(cls, data: dict[str, Any]) -> bool:
        """Validate that a dictionary has all required fields for a Request.

        Tries to create a Request from the dictionary. If it succeeds,
        the fields are valid and returns True. If any ValidationError,
        ValueError, or TypeError occurs, returns False.

        This is a quick validation method without raising exceptions,
        useful for form validation or before database operations.

        Args:
            data: Dictionary potentially containing request data

        Returns:
            True if all required fields are present and valid, False otherwise
        """
        try:
            cls.from_dict(data)
        except (ValidationError, ValueError, TypeError):
            return False

        return True