from enum import Enum
from datetime import datetime
import re

class BloodType(Enum):
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"

class RuleType(Enum):
    """Enumeration for different types of rules."""
    MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS = 90 # in days
    LESS_AGE_IN_YEARS = 18 # in days
    MAX_AGE_IN_YEARS= 65 # in days
    BLOOD_SHELF_LIFE_IN_DAYS = 35 # in days
    LESS_DONOR_WEIGHT_IN_KG = 50 # in days
    LOW_STOCK_THRESHOLD = 5 # in days
    EXPIRATION_WARNING_PERIOD_IN_DAYS = 3  # in days

class RequestStatus(Enum):
    PENDING = "pending"
    FULFILLED = "fulfilled"
    REJECTED = "rejected"

class BloodUnitStatus(Enum):
    AVAILABLE = "available"
    EXPIRED = "expired"
    ISSUED = "issued"

class UserRole(Enum):
    LAB_TECHNICIAN = "lab technician"
    DONOR_COORDINATOR = "donor coordinator"
    HOSPITAL_NURSE = "hospital nurse"



def parse_date(date_string: str) -> datetime:
    """Parse a date in YYYY-MM-DD format and return a datetime object."""
    try:
        return datetime.strptime(date_string, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"Invalid date format: {date_string}. Expected format: YYYY-MM-DD")

def validate_blood_type(blood_type: str) -> BloodType:
    """Validate and return the BloodType enum for a given blood type string."""
    try:
        return BloodType(blood_type)
    except ValueError:
        raise ValueError(f"Invalid blood type: {blood_type}. Expected one of: {[bt.value for bt in BloodType]}")


if __name__ == "__main__":
    # Example usage of parse_date
    try:
        date = parse_date("2027-10-30")
        print(f"Parsed date: {date.strftime('%Y-%m-%d')}")
    except ValueError as e:
        print(e)

    # Example usage of validate_blood_type
    try:
        blood_type = validate_blood_type("A+")
        print(f"Validated blood type: {blood_type.value}")
        print(f"Validated blood type: {blood_type.name}")
        print(f"Validated blood type: {blood_type}")
    except ValueError as e:
        print(e)