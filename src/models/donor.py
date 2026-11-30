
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
    PHONE_PATTERN = re.compile(r"^(?:\+20|20|0)?1[0125]\d{8}$")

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
        self.id = id
        self.name = name
        self.blood_type = blood_type
        self.birth_date = birth_date
        self.weight_kg = weight_kg
        self.phone = phone
        self.last_donation = last_donation

    # --------------------------------------------------
    # ID
    # --------------------------------------------------

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        if (
            not isinstance(value, int)
            or isinstance(value, bool)
            or value <= 0
        ):
            raise ValidationError(
                "ID must be a positive integer",
                "Donor",
            )

        self._id = value

    # --------------------------------------------------
    # Name
    # --------------------------------------------------

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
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
    # Blood Type
    # --------------------------------------------------

    @property
    def blood_type(self) -> BloodType:
        return self._blood_type

    @blood_type.setter
    def blood_type(self, value: BloodType | str) -> None:
        if isinstance(value, BloodType):
            value = value.value

        self._blood_type = validate_blood_type(value)

    # --------------------------------------------------
    # Birth Date
    # --------------------------------------------------

    @property
    def birth_date(self) -> date:
        return self._birth_date

    @birth_date.setter
    def birth_date(self, value: date) -> None:
        if not isinstance(value, date) or isinstance(value, type(None)):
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
    # Weight
    # --------------------------------------------------

    @property
    def weight_kg(self) -> float:
        return self._weight_kg

    @weight_kg.setter
    def weight_kg(self, value: float) -> None:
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
    # Phone
    # --------------------------------------------------

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        if not isinstance(value, str) or not self.PHONE_PATTERN.fullmatch(value):
            raise ValidationError(
                "Invalid Egyptian mobile number",
                "Donor",
            )

        self._phone = value

    # --------------------------------------------------
    # Last Donation
    # --------------------------------------------------

    @property
    def last_donation(self) -> date | None:
        return self._last_donation

    @last_donation.setter
    def last_donation(self, value: date | str | None) -> None:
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
    # Business Logic
    # --------------------------------------------------

    def age(self, on_date: date | None = None) -> int:
        on_date = on_date or date.today()

        years = on_date.year - self.birth_date.year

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
        if self.last_donation is None:
            return None

        on_date = on_date or date.today()

        return (on_date - self.last_donation).days

    def ineligible_reasons(self, on_date: date) -> list[str]:
        reasons = []

        if self.age(on_date) < Rules.LESS_AGE_IN_YEARS.value:
            reasons.append(Rules.LESS_AGE_IN_YEARS.name)

        if self.weight_kg < Rules.LESS_DONOR_WEIGHT_IN_KG.value:
            reasons.append(Rules.LESS_DONOR_WEIGHT_IN_KG.name)

        days = self.days_since_last_donation(on_date)

        if (
            days is not None
            and days
            < Rules.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS.value
        ):
            reasons.append(
                Rules.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS.name
            )

        return reasons

    def is_eligible(self, on_date: date) -> bool:
        return not self.ineligible_reasons(on_date)

    def validate_can_donate(self, on_date: date) -> None:
        reasons = self.ineligible_reasons(on_date)

        if reasons:
            raise ValidationError(
                "Donor is ineligible for donation: "
                + ", ".join(reasons),
                "Donor",
            )

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    @classmethod
    def validate_fields(cls, data: dict[str, Any]) -> bool:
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

        except (ValidationError, ValueError, TypeError):
            return False

        return True

    # --------------------------------------------------
    # Serialization
    # --------------------------------------------------

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Donor:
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
