"""
Writer: Ayman Mohamed
"""

from datetime import date, datetime
from enum import Enum

from .exceptions import ValidationError


class ReadableEnum(Enum):
    """Base enum class that provides a human-readable name format.

    Converts enum member names like "BLOOD_SHELF_LIFE_IN_DAYS" into
    readable strings like "Blood shelf life is less than the minimum required (35 days)"
    by lowercasing, replacing underscores with spaces, and title-casing.
    """

    def readable_name(self) -> str:
        """Return the enum member name with underscores replaced by spaces."""
        return self.name.lower().replace("_", " ").title()


class BloodType(ReadableEnum):
    """ABO and RhD blood types used in blood banking.

    Each member has a string value representing the standard blood type notation
    used in medical settings (e.g., 'A+', 'O-').
    """

    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"


class Rules(ReadableEnum):
    """Constant rules that govern donor eligibility and blood unit management.

    These values come from medical guidelines and define the boundaries
    for safe blood donation and transfusion practices.
    """

    """Minimum days between donations - allows the body to replenish iron"""
    MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS = 90  # in days

    """Minimum age for donors in years"""
    LESS_AGE_IN_YEARS = 18  # in years

    """Maximum age for donors in years - safety boundary"""
    MAX_AGE_IN_YEARS = 65  # in years

    """Shelf life of stored blood in days - after this, units expire"""
    BLOOD_SHELF_LIFE_IN_DAYS = 35  # in days

    """Minimum donor weight in kg for safety"""
    LESS_DONOR_WEIGHT_IN_KG = 50  # in kg

    """Minimum blood stock level in units to avoid critical shortage"""
    LOW_STOCK_THRESHOLD = 5  # in units

    """Warning period before expiration in days - triggers alert"""
    EXPIRATION_WARNING_PERIOD_IN_DAYS = 3  # in days

    @classmethod
    def to_str(cls, rule: Rules) -> str:
        """Convert a rule constant into a human-readable error message.

        Args:
            rule: The Rules enum member to convert

        Returns:
            A descriptive string explaining the rule violation,
            e.g. "Age is above the maximum allowed (65 years)"
        """
        messages = {
            cls.MAX_AGE_IN_YEARS: "Age is above the maximum allowed (65 years)",
            cls.LESS_AGE_IN_YEARS: "Age is below the minimum required (18 years)",
            cls.LESS_DONOR_WEIGHT_IN_KG: "Weight is below the minimum required (50 kg)",
            cls.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS: (
                "Time interval between donations is less than the minimum required (90 days)"
            ),
            cls.BLOOD_SHELF_LIFE_IN_DAYS: (
                "Blood shelf life is less than the minimum required (35 days)"
            ),
            cls.LOW_STOCK_THRESHOLD: "Stock level is below the minimum required (5 units)",
            cls.EXPIRATION_WARNING_PERIOD_IN_DAYS: (
                "Expiration warning period is less than the minimum required (3 days)"
            ),
        }
        return messages[rule]


class RequestStatus(ReadableEnum):
    """Status of a blood request throughout its lifecycle.

    Tracks whether a request is pending (awaiting units),
    fulfilled (all needed units issued), or cancelled.
    """
    PENDING = "pending"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


class BloodUnitStatus(ReadableEnum):
    """Current status of a blood unit in the inventory.

    Tracks whether a unit is available for issue,
    has expired and should be removed, or has been issued to a patient.
    """
    AVAILABLE = "available"
    EXPIRED = "expired"
    ISSUED = "issued"


class UserRole(ReadableEnum):
    """Roles of different users in the blood bank system.

    Defines permissions and responsibilities for each role type.
    """
    LAB_TECHNICIAN = "lab technician"
    DONOR_COORDINATOR = "donor coordinator"
    HOSPITAL_NURSE = "hospital nurse"


def parse_date(date_string: str) -> date:
    """Parse a date string in YYYY-MM-DD format into a date object.

    This is the standard date format used throughout the blood bank system.
    If the string doesn't match the expected format, a ValidationError
    is raised with a clear message.

    Args:
        date_string: A date string in YYYY-MM-DD format (e.g., "2024-12-31")

    Returns:
        A Python date object representing the parsed date

    Raises:
        ValidationError: If the date_string doesn't match YYYY-MM-DD format
    """
    try:
        t = datetime.strptime(date_string, "%Y-%m-%d")
        return t.date()
    except ValueError:
        raise ValidationError(
            f"Invalid date format: {date_string}. Expected format: YYYY-MM-DD"
        )


def validate_blood_type(blood_type: str) -> BloodType:
    """Validate a blood type string and return the corresponding BloodType enum.

    Takes a string like "A+" and converts it to the BloodType enum member.
    If the string isn't a valid blood type, a ValidationError is raised
    listing all acceptable options.

    Args:
        blood_type: A string representing a blood type (e.g., "A+", "O-")

    Returns:
        The corresponding BloodType enum member

    Raises:
        ValidationError: If the blood_type string isn't valid
    """
    try:
        return BloodType(blood_type)
    except ValueError:
        raise ValidationError(
            f"Invalid blood type: {blood_type}. Expected one of: {[bt.value for bt in BloodType]}"
        ) from None


if __name__ == "__main__":
    # Example usage of parse_date
    try:
        parsed_date = parse_date("2027-10-30")
        print(f"Parsed date: {parsed_date}")
    except ValidationError as e:
        print(e)

    # Example usage of validate_blood_type
    try:
        blood_type = validate_blood_type("A+")
        print(f"Validated blood type: {blood_type.value}")
        print(f"Validated blood type: {blood_type.name}")
        print(f"Validated blood type: {blood_type}")
    except ValidationError as e:
        print(e)