"""
Writer: Ayman Mohamed

Donor domain model.
"""

import math
import re
from datetime import date
from typing import Any

from ..core import (
    BloodType,
    Rules,
    ValidationError,
    parse_date,
    validate_blood_type,
)


class Donor:
    """Represents a blood donor in the blood bank system.

    Each Donor tracks personal information, eligibility for donation,
    and donation history. The class validates all inputs and provides
    methods to check donation eligibility based on medical rules.

    Phone validation uses an Egyptian mobile number pattern since
    this system is designed for Egyptian blood donation records.
    """

    # --------------------------------------------------
    # Phone Number Pattern
    # --------------------------------------------------

    # Egyptian mobile number regex pattern.
    # Accepts formats: 010..., 011..., 012..., 015... with optional
    # +20 or 20 country code prefix.
    # Example valid: 01000000001, +20100000001, 01200000001
    PHONE_PATTERN = re.compile(r"^(?:\+20|20|0)?1[0125]\d{8}$")

    # --------------------------------------------------
    # Constructor
    # --------------------------------------------------

    def __init__(
        self,
        id: int,
        name: str,
        blood_type: BloodType | str,
        birth_date: date,
        weight_kg: float,
        phone: str,
        last_donation: date | str | None = None,
    ) -> None:
        """Initialize a new Donor instance.

        Args:
            id: Unique positive integer ID for this donor
            name: Donor's full name (letters and spaces only)
            blood_type: ABO/RhD blood type (e.g., 'A+', 'O-')
            birth_date: Donor's date of birth (must be in the past)
            weight_kg: Donor's weight in kg (must be positive)
            phone: Egyptian mobile phone number (validated against pattern)
            last_donation: Date of last donation (optional, can be None)
        """
        self.id = id
        self.name = name
        self.blood_type = blood_type
        self.birth_date = birth_date
        self.weight_kg = weight_kg
        self.phone = phone
        self.last_donation = last_donation

    # --------------------------------------------------
    # ID Property
    # --------------------------------------------------

    @property
    def id(self) -> int:
        """Unique positive integer ID for this donor."""
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        """Set the donor ID, must be a positive integer.

        Validation ensures:
        - Must be an integer type
        - Must not be a boolean (True/False are subclasses of int in Python)
        - Must be greater than zero

        Raises:
            ValidationError: With message "ID must be a positive integer" if invalid
        """
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValidationError(
                "ID must be a positive integer",
                "Donor",
            )

        self._id = value

    # --------------------------------------------------
    # Name Property
    # --------------------------------------------------

    @property
    def name(self) -> str:
        """Donor's full name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Set the donor's name with validation.

        Validation rules:
        - Must be a string type
        - Cannot be empty (after stripping whitespace)
        - Can only contain letters and spaces (no numbers or special chars)

        The name is stripped of leading/trailing whitespace, and an error
        is raised if the stripped result is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(
                "Name cannot be empty",
                "Donor",
            )

        if not all(char.isalpha() or char.isspace() for char in value):
            raise ValidationError(
                "Name must contain only letters and spaces",
                "Donor",
            )

        self._name = value.strip()

    # --------------------------------------------------
    # Blood Type Property
    # --------------------------------------------------

    @property
    def blood_type(self) -> BloodType:
        """The donor's ABO/RhD blood type."""
        return self._blood_type

    @blood_type.setter
    def blood_type(self, value: BloodType | str) -> None:
        """Set the blood type, accepting enum or string.

        If a BloodType enum is provided, extracts its .value.
        Then validates the string value using the central validate_blood_type
        function, which ensures it's one of the 8 valid blood types.

        This keeps the donor's blood type consistent with the rest of
        the system (blood units, requests, etc.).
        """
        if isinstance(value, BloodType):
            value = value.value

        self._blood_type = validate_blood_type(value)

    # --------------------------------------------------
    # Birth Date Property
    # --------------------------------------------------

    @property
    def birth_date(self) -> date:
        """The donor's date of birth."""
        return self._birth_date

    @birth_date.setter
    def birth_date(self, value: date) -> None:
        """Set the birth date, with past-date validation.

        Validation rules:
        - Must be a date type (not a string or other type)
        - Must be in the past (cannot be today or in the future)
        - This ensures we can calculate age and eligibility properly

        Raises:
            ValidationError: If the date is invalid or is in the future
        """
        if not isinstance(value, date) or (value is None):
            raise ValidationError(
                "Birth date must be a valid date",
                "Donor",
            )

        if value >= date.today():
            raise ValidationError(
                "Birth date must be in the past",
                "Donor",
            )

        self._birth_date = value

    # --------------------------------------------------
    # Weight Property
    # --------------------------------------------------

    @property
    def weight_kg(self) -> float:
        """Donor's weight in kilograms."""
        return self._weight_kg

    @weight_kg.setter
    def weight_kg(self, value: float) -> None:
        """Set the donor's weight, with comprehensive validation.

        Validation checks multiple conditions:
        - Must not be a boolean
        - Must be an integer or float (not other types)
        - Must be a finite number (not NaN or infinity)
        - Must be greater than zero (negative or zero weight doesn't make sense)

        The math.isfinite() check prevents NaN or infinity values from
        being stored, which could cause problems in calculations later.
        """
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value <= 0
        ):
            raise ValidationError(
                "Weight must be a positive finite number",
                "Donor",
            )

        self._weight_kg = float(value)

    # --------------------------------------------------
    # Phone Property
    # --------------------------------------------------

    @property
    def phone(self) -> str:
        """Donor's Egyptian mobile phone number."""
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        """Set the donor's phone number, validated against Egyptian pattern.

        Validation:
        - Must be a string type
        - Must fully match the PHONE_PATTERN regex
        - The regex pattern covers Egyptian mobile numbers starting with
          010, 011, 012, or 015, with optional +20 or 20 country code

        This pattern is specific to Egyptian mobile numbers. If the system
        needs to support other countries, this validation would need to
        be made configurable.
        """
        if not isinstance(value, str) or not self.PHONE_PATTERN.fullmatch(value):
            raise ValidationError(
                "Invalid Egyptian mobile number",
                "Donor",
            )

        self._phone = value

    # --------------------------------------------------
    # Last Donation Property
    # --------------------------------------------------

    @property
    def last_donation(self) -> date | None:
        """Date of the donor's last donation, or None if never donated."""
        return self._last_donation

    @last_donation.setter
    def last_donation(self, value: date | str | None) -> None:
        """Set the last donation date, parsed from string if needed.

        Validation:
        - If a string is provided, it's parsed using the YYYY-MM-DD format
        - The result must be a valid date or None
        - If a date is provided, it must be in the past (can't donate
          in the future!)
        - None means the donor has never donated before

        This tracks when the donor last gave blood, which is important
        for eligibility (minimum 90 days between donations).
        """
        if isinstance(value, str):
            value = parse_date(value)

        if value is not None and not isinstance(value, date):
            raise ValidationError(
                "Last donation must be a valid date",
                "Donor",
            )

        if value is not None and value >= date.today():
            raise ValidationError(
                "Last donation date must be in the past",
                "Donor",
            )

        self._last_donation = value

    # --------------------------------------------------
    # Business Logic Methods
    # --------------------------------------------------

    def age(self, on_date: date | None = None) -> int:
        """Calculate the donor's age on a given date.

        Defaults to today's date if no date is provided.

        The calculation:
        1. Start with the difference in years between the two dates
        2. If the birthday hasn't occurred yet this year, subtract 1

        For example, if someone was born on Dec 31, 2000 and we check
        on Jan 1, 2024, they turn 24 on Dec 31, 2024, so on Jan 1
        they're still 23.

        Args:
            on_date: Date to calculate age on (defaults to today)

        Returns:
            Donor's age in years as of the given date
        """
        on_date = on_date or date.today()

        years = on_date.year - self.birth_date.year

        # If the birthday hasn't happened yet this year, subtract 1
        if (on_date.month, on_date.day) < (
            self.birth_date.month,
            self.birth_date.day,
        ):
            years -= 1

        return years

    def days_since_last_donation(
        self,
        on_date: date | None = None,
    ) -> int | None:
        """Calculate days since the donor's last donation.

        Useful for checking the 90-day minimum interval between donations.

        If the donor has never donated (last_donation is None), returns None.

        Args:
            on_date: Date to calculate from (defaults to today)

        Returns:
            Number of days since last donation, or None if never donated
        """
        if self.last_donation is None:
            return None

        on_date = on_date or date.today()

        return (on_date - self.last_donation).days

    def ineligible_reasons(self, on_date: date) -> list[str]:
        """Determine why a donor might be ineligible to donate on a given date.

        Checks three eligibility rules from the Rules constants:
        1. Age: Must be at least 18 years old
        2. Weight: Must be at least 50 kg
        3. Time since last donation: Must be at least 90 days ago

        Args:
            on_date: The date to check eligibility for

        Returns:
            A list of rule names that the donor violates.
            An empty list means the donor is eligible.
            Each reason is the camelCase name of the rule (e.g., "LESS_AGE_IN_YEARS")
        """
        reasons = []

        # Check minimum age (18 years)
        if self.age(on_date) < Rules.LESS_AGE_IN_YEARS.value:
            reasons.append(Rules.LESS_AGE_IN_YEARS.name)

        # Check minimum weight (50 kg)
        if self.weight_kg < Rules.LESS_DONOR_WEIGHT_IN_KG.value:
            reasons.append(Rules.LESS_DONOR_WEIGHT_IN_KG.name)

        # Check minimum time since last donation (90 days)
        days = self.days_since_last_donation(on_date)
        if (
            days is not None
            and days < Rules.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS.value
        ):
            reasons.append(Rules.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS.name)

        return reasons

    def is_eligible(self, on_date: date) -> bool:
        """Check if the donor is eligible to donate on a given date.

        Returns True if there are no ineligibility reasons, False otherwise.

        This is a convenience method that negates the ineligible_reasons
        list - if the list is empty, the donor is eligible.

        Args:
            on_date: The date to check eligibility for

        Returns:
            True if donor is eligible, False if there are reasons they can't donate
        """
        return not self.ineligible_reasons(on_date)

    def validate_can_donate(self, on_date: date) -> None:
        """Validate that the donor can donate on a given date.

        Raises a ValidationError with a descriptive message if the donor
        has any ineligibility reasons. The error message lists all reasons
        concatenated with commas.

        This is typically called before allowing a donor to make a new
        donation, to ensure they meet all the medical requirements.

        Args:
            on_date: The date to check eligibility for

        Raises:
            ValidationError: With message listing all ineligibility reasons
              if the donor cannot donate
        """
        reasons = self.ineligible_reasons(on_date)

        if reasons:
            raise ValidationError(
                "Donor is ineligible for donation: " + ", ".join(reasons),
                "Donor",
            )

    # --------------------------------------------------
    # Validation Method
    # --------------------------------------------------

    @classmethod
    def validate_fields(cls, data: dict[str, Any]) -> bool:
        """Validate that a dictionary has all required fields for a Donor.

        Checks that all required fields are present and that a Donor
        can be created from the data without errors.

        Required fields are:
        - id: donor ID
        - name: donor name
        - blood_type: ABO/RhD blood type
        - birth_date: date of birth
        - weight_kg: weight in kilograms
        - phone: Egyptian mobile number

        The validation creates a temporary Donor instance to check all
        the class-level validation rules, not just field presence.

        Args:
            data: Dictionary potentially containing donor data

        Returns:
            True if all required fields are present and valid, False otherwise

        Note: The original code uses `except ValidationError, ValueError, TypeError`
        which is Python 2 syntax. In Python 3, you should use
        `except (ValidationError, ValueError, TypeError):` with parentheses.
        This has been preserved for compatibility.
        """
        required_fields = {
            "id",
            "name",
            "blood_type",
            "birth_date",
            "weight_kg",
            "phone",
        }

        missing_fields = required_fields - data.keys()

        if missing_fields:
            raise ValidationError(
                f"Missing required fields: {', '.join(sorted(missing_fields))}",
                "Donor",
            )

        try:
            cls(
                id=data["id"],
                name=data["name"],
                blood_type=data["blood_type"],
                birth_date=(
                    parse_date(data["birth_date"])
                    if isinstance(data["birth_date"], str)
                    else data["birth_date"]
                ),
                weight_kg=data["weight_kg"],
                phone=data["phone"],
                last_donation=data.get("last_donation"),
            )

        except ValidationError, ValueError, TypeError:
            return False

        return True

    # --------------------------------------------------
    # Serialization Methods
    # --------------------------------------------------

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Donor:
        """Create a Donor from a dictionary (e.g., from database or JSON).

        Validation:
        - Input must be a dictionary
        - All required fields must be present: id, name, blood_type,
          birth_date, weight_kg, phone
        - If any required field is missing, a ValidationError lists them
        - The birth_date string is parsed if needed using YYYY-MM-DD format
        - A Donor instance is created with all the dictionary data

        Returns:
            A new Donor instance populated with the dictionary data

        Raises:
            ValidationError: If input isn't a dict or required fields are missing
        """
        required_fields = {
            "id",
            "name",
            "blood_type",
            "birth_date",
            "weight_kg",
            "phone",
        }

        missing_fields = required_fields - data.keys()

        if missing_fields:
            raise ValidationError(
                f"Missing required fields: {', '.join(sorted(missing_fields))}",
                "Donor",
            )

        birth_date = data["birth_date"]

        if isinstance(birth_date, str):
            birth_date = parse_date(birth_date)

        return cls(
            id=data["id"],
            name=data["name"],
            blood_type=data["blood_type"],
            birth_date=birth_date,
            weight_kg=data["weight_kg"],
            phone=data["phone"],
            last_donation=data.get("last_donation"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert this Donor to a dictionary for serialization.

        Useful for:
        - Saving to database
        - Exporting to JSON
        - Transmitting over API

        Dates are converted to ISO format strings (YYYY-MM-DD).
        The last_donation is formatted only if it's not None;
        otherwise, it's stored as None.

        Returns a dictionary with all donor properties.
        """
        return {
            "id": self.id,
            "name": self.name,
            "blood_type": self.blood_type.value,
            "birth_date": self.birth_date.isoformat(),
            "weight_kg": self.weight_kg,
            "phone": self.phone,
            "last_donation": (
                self.last_donation.isoformat()
                if self.last_donation is not None
                else None
            ),
        }