"""
Writer: Ayman Mohamed
"""

from datetime import date, datetime
from enum import Enum

from .exceptions import ValidationError


class ReadableEnum(Enum):
    def readable_name(self) -> str:
        """Return the enum member name with underscores replaced by spaces."""
        return self.name.lower().replace("_", " ").title()


class BloodType(Enum):
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"


class Rules(ReadableEnum):
    """Enumeration for different types of rules."""

    MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS = 90  # in days
    LESS_AGE_IN_YEARS = 18  # in years
    MAX_AGE_IN_YEARS = 65  # in years
    BLOOD_SHELF_LIFE_IN_DAYS = 35  # in days
    LESS_DONOR_WEIGHT_IN_KG = 50  # in kg
    LOW_STOCK_THRESHOLD = 5  # in units
    EXPIRATION_WARNING_PERIOD_IN_DAYS = 3  # in days

    @classmethod
    def to_str(cls, rule: Rules) -> str:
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
    PENDING = "pending"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


class BloodUnitStatus(ReadableEnum):
    AVAILABLE = "available"
    EXPIRED = "expired"
    ISSUED = "issued"


class UserRole(ReadableEnum):
    LAB_TECHNICIAN = "lab technician"
    DONOR_COORDINATOR = "donor coordinator"
    HOSPITAL_NURSE = "hospital nurse"


def parse_date(date_string: str) -> date:
    """Parse a date in YYYY-MM-DD format and return a datetime object."""

    try:
        t = datetime.strptime(date_string, "%Y-%m-%d")
        return t.date()
    except ValueError:
        raise ValidationError(
            f"Invalid date format: {date_string}. Expected format: YYYY-MM-DD"
        )


def validate_blood_type(blood_type: str) -> BloodType:
    """Validate and return the BloodType enum for a given blood type string."""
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
