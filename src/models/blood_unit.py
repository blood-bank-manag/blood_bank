"""
Writer: Anas Ahmed Mohamed
Writer: Ayman Mohamed

BloodUnit domain model.
"""

import re
from datetime import date, timedelta
from typing import Any

from ..core import (
    BloodType,
    BloodUnitStatus,
    ErrorMessage,
    Rules,
    ValidationError,
    error_message,
    parse_date,
    validate_blood_type,
)


class BloodUnit:
    """Represents a unit of collected blood in the blood bank inventory.

    Each BloodUnit tracks identification, blood type, collection and expiration
    dates, current status, and its relationship to donors and requests.
    """

    # ------------------------------------------------------------
    # Barcode Pattern
    # ------------------------------------------------------------

    # Blood units are identified by a barcode in the format "U-XXX"
    # where XXX is a 3-digit number (1-999). This pattern ensures
    # consistent formatting across all units.
    BARCODE_PATTERN = re.compile(r"U-\d{3}")

    # ------------------------------------------------------------
    # Constructor
    # ------------------------------------------------------------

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
        """Initialize a new BloodUnit instance.

        Args:
            id: Unique positive integer identifier for this unit
            barcode: Barcode in format 'U-XXX' (e.g., 'U-001')
            donor_id: ID of the donor who provided this blood
            blood_type: ABO and RhD blood type (e.g., 'A+', 'O-')
            collected: Date when the blood was collected
            expires: Date when this unit expires (must be after collection)
            status: Current status (available, issued, or expired)
            request_id: Optional ID of the request this unit was issued for
        """
        self.id = id
        self.barcode = barcode
        self.donor_id = donor_id
        self.blood_type = blood_type
        self.collected = collected
        self.expires = expires
        self.status = status
        self.request_id = request_id
        # Automatically check if the unit has already expired
        self.update_status()

    # ------------------------------------------------------------
    # ID Property
    # ------------------------------------------------------------

    @property
    def id(self) -> int:
        """Unique positive integer identifier for this blood unit."""
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        """Set the unit ID, must be a positive integer.

        Validation ensures the ID is:
        - Not a boolean (True/False are technically integers in Python)
        - Actually an integer type
        - Greater than zero

        Raises:
            ValidationError: If ID doesn't meet the criteria
        """
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="id"),
                field="BloodUnit",
            )

        self._id = value

    # ------------------------------------------------------------
    # Barcode Property
    # ------------------------------------------------------------

    @property
    def barcode(self) -> str:
        """The unit's barcode identifier in 'U-XXX' format."""
        return self._barcode

    @barcode.setter
    def barcode(self, value: str) -> None:
        """Set the barcode, must match the 'U-XXX' format.

        Validation checks:
        - Value must be a string
        - Must fully match the BARCODE_PATTERN (U followed by exactly 3 digits)
        - Error message includes the expected format for clarity

        Raises:
            ValidationError: If barcode format is invalid
        """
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
    # Donor ID Property
    # ------------------------------------------------------------

    @property
    def donor_id(self) -> int:
        """The ID of the donor who donated this blood unit."""
        return self._donor_id

    @donor_id.setter
    def donor_id(self, value: int) -> None:
        """Set the donor ID, must be a positive integer.

        Same validation rules as the unit ID - must be a positive integer,
        not a boolean, and of integer type.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="donor_id"),
                field="BloodUnit",
            )

        self._donor_id = value

    # ------------------------------------------------------------
    # Blood Type Property
    # ------------------------------------------------------------

    @property
    def blood_type(self) -> BloodType:
        """The ABO/RhD blood type of this unit."""
        return self._blood_type

    @blood_type.setter
    def blood_type(self, value: BloodType | str) -> None:
        """Set the blood type, accepting either a BloodType enum or string.

        If a string is provided, it's validated and converted to the
        BloodType enum. If the value isn't a valid BloodType enum after
        conversion, a ValidationError is raised.

        Validation ensures only valid ABO/RhD blood types are stored.
        """
        if isinstance(value, str):
            value = validate_blood_type(value)

        if not isinstance(value, BloodType):
            raise ValidationError(
                error_message(ErrorMessage.INVALID_BLOOD_TYPE),
                field="BloodUnit",
            )

        self._blood_type = value

    # ------------------------------------------------------------
    # Collection Date Property
    # ------------------------------------------------------------

    @property
    def collected(self) -> date:
        """The date this blood unit was collected from the donor."""
        return self._collected

    @collected.setter
    def collected(self, value: date | str) -> None:
        """Set the collection date, parsed from string if needed.

        Validation:
        - If a string is provided, it's parsed using the YYYY-MM-DD format
        - The result must be a valid date object
        - The collection date cannot be in the future (blood can't be
          collected before today)

        Raises:
            ValidationError: If the date is invalid or in the future
        """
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
    # Expiration Date Property
    # ------------------------------------------------------------

    @property
    def expires(self) -> date:
        """The expiration date of this blood unit."""
        return self._expires

    @expires.setter
    def expires(self, value: date | str) -> None:
        """Set the expiration date, parsed from string if needed.

        Validation:
        - If a string is provided, it's parsed using YYYY-MM-DD format
        - The result must be a valid date object
        - Expiration date must be AFTER the collection date (can't expire
          before it was collected!)
        - We check this after ensuring _collected exists

        Raises:
            ValidationError: If the date is invalid or before collection date
        """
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
    # Status Property
    # ------------------------------------------------------------

    @property
    def status(self) -> BloodUnitStatus:
        """Current status of this blood unit (available, issued, or expired)."""
        return self._status

    @status.setter
    def status(self, value: BloodUnitStatus | str) -> None:
        """Set the status, accepting either BloodUnitStatus enum or string.

        Validation converts string values to the BloodUnitStatus enum.
        If the string doesn't match a valid status, a ValidationError is raised.

        The status can be one of:
        - AVAILABLE: Unit can be issued to a patient
        - ISSUED: Unit has been given to a patient
        - EXPIRED: Unit has passed its expiration date
        """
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
    # Request ID Property
    # ------------------------------------------------------------

    @property
    def request_id(self) -> int | None:
        """Optional ID of the request this unit was issued for.

        None means the unit is not currently assigned to any request.
        """
        return self._request_id

    @request_id.setter
    def request_id(self, value: int | None) -> None:
        """Set the request ID, must be a positive integer or None.

        If a value is provided, it must be:
        - Not a boolean
        - An integer type
        - Greater than zero

        If None is passed, the unit is not associated with any request.
        """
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
    # Expiration Logic Methods
    # ------------------------------------------------------------

    def days_left(self) -> int:
        """Return the number of days remaining until this unit expires.

        Calculates the difference between the expiration date and today.
        A positive number means the unit is still valid; 0 or negative
        means it's expired.

        Returns:
            Number of days remaining (can be negative if already expired)
        """
        return (self.expires - date.today()).days

    @property
    def is_expired(self) -> bool:
        """Check whether this unit has passed its expiration date.

        Returns:
            True if today's date is past the expiration date, False otherwise
        """
        return date.today() > self.expires

    def is_expiring_soon(self) -> bool:
        """Check whether this unit expires within the warning period.

        A unit is considered "expiring soon" if:
        - It hasn't already expired
        - It has 3 days or fewer until expiration (per Rules.EXPIRATION_WARNING_PERIOD_IN_DAYS)

        This is useful for triggering alerts to move older stock first
        (FEFO - First Expired, First Out).

        Returns:
            True if the unit expires within the warning period, False otherwise
        """
        return (
            not self.is_expired
            and 0 <= self.days_left()
            <= Rules.EXPIRATION_WARNING_PERIOD_IN_DAYS.value
        )

    def update_status(self) -> None:
        """Automatically update the unit's status based on expiration.

        If the unit has expired (today > expiration date), its status
        is changed to EXPIRED. This helps keep the inventory accurate
        without manual status updates.
        """
        if self.is_expired:
            self.status = BloodUnitStatus.EXPIRED

    # ------------------------------------------------------------
    # Serialization Methods
    # ------------------------------------------------------------

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BloodUnit:
        """Create a BloodUnit from a dictionary (e.g., from database or JSON).

        Validation:
        - Input must be a dictionary
        - All required fields must be present: id, barcode, donor_id,
          blood_type, collected, expires, status, request_id
        - If any required field is missing, a ValidationError lists them
        - If the data can't be used to create the unit, the error message
          is preserved

        Returns:
            A new BloodUnit instance populated with the dictionary data

        Raises:
            ValidationError: If input isn't a dict or required fields are missing
        """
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
        """Convert this BloodUnit to a dictionary for serialization.

        Useful for:
        - Saving to database
        - Exporting to JSON
        - Transmitting over API

        Returns a dictionary with all unit properties, converting dates
        to ISO format strings and enums to their values.
        """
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
        """Generate a barcode string in 'U-XXX' format from a unit number.

        The number must be:
        - An integer (not boolean)
        - Between 1 and 999 inclusive

        The resulting barcode will be zero-padded to 3 digits
        (e.g., make_barcode(1) returns "U-001", make_barcode(42) returns "U-042").

        Raises:
            ValidationError: If the number doesn't meet the criteria
        """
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
        """Factory method to create a new BloodUnit with proper expiration calculation.

        This is the recommended way to create new units because it:
        1. Parses the collected date from string if needed
        2. Automatically calculates the expiration date using the blood
           shelf life rule (35 days by default)
        3. Sets the initial status to AVAILABLE
        4. Validates all inputs before creating the unit

        The expiration is calculated as: collected + BLOOD_SHELF_LIFE_IN_DAYS

        Args:
            id: Unique positive integer ID
            barcode: Barcode in 'U-XXX' format
            donor_id: ID of the donor
            blood_type: ABO/RhD blood type
            collected: Date the blood was collected

        Returns:
            A new BloodUnit instance with status AVAILABLE and properly
            calculated expiration date
        """
        if isinstance(collected, str):
            collected = parse_date(collected)

        if not isinstance(collected, date):
            raise ValidationError(
                error_message(ErrorMessage.BAD_VALUE, field="collected"),
                field="BloodUnit",
            )

        # Calculate expiration: collected date + shelf life rule (35 days)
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