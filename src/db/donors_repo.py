
"""
db/donors_repo.py
Owner: Eyad (Data tier)

All database operations on the donors table.
"""

import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from typing import Any, Dict, Iterator, List, Optional, Union

from core import messages
from core.constants import Rules, parse_date, validate_blood_type
from core.exceptions import ValidationError
from db.connection import get_connection, row_to_dict, rows_to_dicts


Donor = Dict[str, Any]
DateLike = Union[date, str]


# --------------------------------------------------------------------------
# INTERNAL HELPERS
# --------------------------------------------------------------------------

@contextmanager
def _use_conn(
    conn: Optional[sqlite3.Connection] = None,
) -> Iterator[sqlite3.Connection]:
    """
    Use an existing connection or create a new one.

    If conn is provided:
        - Do not commit.
        - Do not close.

    If conn is not provided:
        - Create a connection.
        - Commit on success.
        - Rollback on error.
        - Close the connection.
    """

    if conn is not None:
        yield conn
        return

    own = get_connection()

    try:
        yield own
        own.commit()

    except Exception:
        own.rollback()
        raise

    finally:
        own.close()


def _to_iso(value: Optional[DateLike]) -> Optional[str]:
    """Convert date or YYYY-MM-DD string into ISO format."""

    if value is None:
        return None

    if isinstance(value, date):
        return value.isoformat()

    return parse_date(value).isoformat()


def _to_date(value: Optional[DateLike]) -> date:
    """Convert a date or string into a date object."""

    if value is None:
        return date.today()

    if isinstance(value, date):
        return value

    return parse_date(value)


def _phone_error() -> str:
    """Return the standard duplicate phone error message."""

    return messages.error_message(
        messages.ErrorMessage.PHONE_ALREADY_REGISTERED
    )


def _donor_units_error() -> str:
    """Return the standard donor deletion error message."""

    return messages.error_message(
        messages.ErrorMessage.DONOR_HAS_BLOOD_UNITS
    )


# --------------------------------------------------------------------------
# CREATE
# --------------------------------------------------------------------------

def add_donor(
    name: str,
    blood_type: str,
    birth_date: DateLike,
    weight_kg: float,
    phone: str,
    last_donation: Optional[DateLike] = None,
    conn: Optional[sqlite3.Connection] = None,
) -> int:
    """
    Insert a new donor and return the new donor ID.

    Raises ValidationError if the phone number already exists.
    """

    # Validate blood type using the existing constants function.
    blood_type = validate_blood_type(blood_type).value

    sql = """
        INSERT INTO donors (
            name,
            blood_type,
            birth_date,
            weight_kg,
            phone,
            last_donation
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """

    params = (
        name.strip(),
        blood_type,
        _to_iso(birth_date),
        weight_kg,
        phone.strip(),
        _to_iso(last_donation),
    )

    try:
        with _use_conn(conn) as c:
            cur = c.execute(sql, params)
            return cur.lastrowid

    except sqlite3.IntegrityError as e:
        if "phone" in str(e).lower():
            raise ValidationError(
                _phone_error(),
                field="phone",
            ) from e

        raise


# --------------------------------------------------------------------------
# READ
# --------------------------------------------------------------------------

def get_donor(donor_id: int) -> Optional[Donor]:
    """Return one donor as a dictionary or None if not found."""

    with _use_conn() as c:
        row = c.execute(
            "SELECT * FROM donors WHERE id = ?",
            (donor_id,),
        ).fetchone()

        return row_to_dict(row)


def list_donors() -> List[Donor]:
    """Return all donors ordered by ID."""

    with _use_conn() as c:
        rows = c.execute(
            "SELECT * FROM donors ORDER BY id"
        ).fetchall()

        return rows_to_dicts(rows)


def search_donors(
    text: str = "",
    blood_type: Optional[str] = None,
) -> List[Donor]:
    """
    Search donors by name or phone.

    Blood type is an optional additional filter.
    """

    sql = """
        SELECT * FROM donors
        WHERE (name LIKE ? OR phone LIKE ?)
    """

    pattern = f"%{(text or '').strip()}%"
    params: List[Any] = [pattern, pattern]

    if blood_type:
        blood_type = validate_blood_type(blood_type).value

        sql += " AND blood_type = ?"
        params.append(blood_type)

    sql += " ORDER BY name"

    with _use_conn() as c:
        rows = c.execute(sql, params).fetchall()

        return rows_to_dicts(rows)


def eligible_donors(
    today: Optional[DateLike] = None,
) -> List[Donor]:
    """
    Return donors who never donated or whose last donation
    was at least the minimum required interval ago.

    Age and weight eligibility are checked in the logic tier.
    """

    today_date = _to_date(today)

    minimum_days = (
        Rules.MINIMUM_TIME_INTERVAL_BETWEEN_DONATIONS_IN_DAYS.value
    )

    cutoff = (
        today_date - timedelta(days=minimum_days)
    ).isoformat()

    sql = """
        SELECT * FROM donors
        WHERE last_donation IS NULL OR last_donation <= ?
        ORDER BY id
    """

    with _use_conn() as c:
        rows = c.execute(sql, (cutoff,)).fetchall()

        return rows_to_dicts(rows)


# --------------------------------------------------------------------------
# UPDATE
# --------------------------------------------------------------------------

def update_donor(
    donor_id: int,
    phone: Optional[str] = None,
    weight_kg: Optional[float] = None,
    conn: Optional[sqlite3.Connection] = None,
) -> bool:
    """
    Update phone and/or weight.

    Returns:
        True: A donor was updated.
        False: No fields were provided or donor was not found.
    """

    fields: List[str] = []
    params: List[Any] = []

    if phone is not None:
        fields.append("phone = ?")
        params.append(phone.strip())

    if weight_kg is not None:
        fields.append("weight_kg = ?")
        params.append(weight_kg)

    if not fields:
        return False

    params.append(donor_id)

    sql = f"""
        UPDATE donors
        SET {', '.join(fields)}
        WHERE id = ?
    """

    try:
        with _use_conn(conn) as c:
            cur = c.execute(sql, params)

            return cur.rowcount > 0

    except sqlite3.IntegrityError as e:
        if "phone" in str(e).lower():
            raise ValidationError(
                _phone_error(),
                field="phone",
            ) from e

        raise


def update_last_donation(
    donor_id: int,
    donation_date: DateLike,
    conn: Optional[sqlite3.Connection] = None,
) -> bool:
    """
    Update the donor's last donation date.

    Accepts an optional connection to participate
    in the same transaction as other operations.
    """

    with _use_conn(conn) as c:
        cur = c.execute(
            """
            UPDATE donors
            SET last_donation = ?
            WHERE id = ?
            """,
            (_to_iso(donation_date), donor_id),
        )

        return cur.rowcount > 0


# --------------------------------------------------------------------------
# DELETE
# --------------------------------------------------------------------------

def delete_donor(
    donor_id: int,
    conn: Optional[sqlite3.Connection] = None,
) -> bool:
    """
    Delete a donor.

    Returns:
        True: Donor deleted.
        False: Donor not found.

    Raises ValidationError if the donor has blood units.
    """

    try:
        with _use_conn(conn) as c:

            count = c.execute(
                """
                SELECT COUNT(*)
                FROM blood_units
                WHERE donor_id = ?
                """,
                (donor_id,),
            ).fetchone()[0]

            if count > 0:
                raise ValidationError(_donor_units_error())

            cur = c.execute(
                "DELETE FROM donors WHERE id = ?",
                (donor_id,),
            )

            return cur.rowcount > 0

    except sqlite3.IntegrityError as e:
        raise ValidationError(
            _donor_units_error()
        ) from e


# --------------------------------------------------------------------------
# SELF TEST
# --------------------------------------------------------------------------

def _demo() -> None:
    """
    Run a quick test using a temporary database.

    Run from project root:
        python -m db.donors_repo
    """

    import os
    import tempfile

    from db import connection

    results: List[bool] = []

    def check(label: str, condition: bool) -> None:
        results.append(condition)

        print(
            f"[{'PASS' if condition else 'FAIL'}] {label}"
        )

    def error_of(func, *args, **kwargs) -> Optional[str]:
        try:
            func(*args, **kwargs)

        except ValidationError as e:
            return str(e)

        return None

    phone_error = _phone_error()
    units_error = _donor_units_error()

    original_db_path = connection.DB_PATH

    tmp = tempfile.NamedTemporaryFile(
        suffix=".db",
        delete=False,
    )

    tmp_path = tmp.name
    tmp.close()

    try:
        connection.set_db_path(tmp_path)
        connection.init_db()

        # ---- ADD DONORS

        karim = add_donor(
            "Karim M.", "O-", "1995-03-15",
            78, "0100", "2026-08-26"
        )

        sara = add_donor(
            "Sara", "A+", "1998-07-10",
            62, "0111", date(2026, 11, 1)
        )

        omar = add_donor(
            "Omar", "B+", "2000-01-20",
            48, "0122"
        )

        check(
            "add_donor returns IDs 1, 2, 3",
            [karim, sara, omar] == [1, 2, 3],
        )

        check(
            "Duplicate phone is rejected",
            error_of(
                add_donor,
                "X", "A-", "1990-01-01",
                70, "0100",
            ) == phone_error,
        )

        # ---- GET / LIST

        found = get_donor(karim)

        check(
            "get_donor returns a dictionary",
            isinstance(found, dict)
            and found["name"] == "Karim M.",
        )

        check(
            "Missing donor returns None",
            get_donor(999) is None,
        )

        check(
            "list_donors returns 3 donors",
            len(list_donors()) == 3,
        )

        # ---- SEARCH

        check(
            "Search by name",
            [d["id"] for d in search_donors("kar")]
            == [karim],
        )

        check(
            "Search by phone",
            len(search_donors("01")) == 3,
        )

        check(
            "Search with blood type filter",
            [d["id"] for d in search_donors("", "A+")]
            == [sara],
        )

        check(
            "Search with no match",
            search_donors("zzz") == [],
        )

        # ---- ELIGIBLE DONORS

        eligible_ids = [
            d["id"]
            for d in eligible_donors("2026-12-01")
        ]

        check(
            "Eligible donors",
            eligible_ids == [karim, omar],
        )

        check(
            "eligible_donors accepts date objects",
            isinstance(
                eligible_donors(date(2026, 12, 1)),
                list,
            ),
        )

        # ---- UPDATE

        check(
            "Update donor weight",
            update_donor(omar, weight_kg=55) is True,
        )

        w = get_donor(omar)

        check(
            "Weight was saved",
            w is not None and w["weight_kg"] == 55,
        )

        check(
            "Update with no fields returns False",
            update_donor(omar) is False,
        )

        check(
            "Update missing donor returns False",
            update_donor(999, weight_kg=60) is False,
        )

        check(
            "Duplicate phone during update is rejected",
            error_of(
                update_donor,
                sara,
                phone="0100",
            ) == phone_error,
        )

        check(
            "Update last donation",
            update_last_donation(
                omar, "2026-12-01"
            ) is True,
        )

        d = get_donor(omar)

        check(
            "Last donation was saved",
            d is not None
            and d["last_donation"] == "2026-12-01",
        )

        # ---- DELETE

        with _use_conn() as c:
            c.execute(
                """
                INSERT INTO blood_units
                (barcode, donor_id, blood_type, collected, expires)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "U-001",
                    karim,
                    "O-",
                    "2026-11-20",
                    "2026-12-25",
                ),
            )

        check(
            "Cannot delete donor with blood units",
            error_of(delete_donor, karim) == units_error,
        )

        check(
            "Delete donor without blood units",
            delete_donor(sara) is True,
        )

        check(
            "Deleted donor is really gone",
            get_donor(sara) is None,
        )

        check(
            "Delete missing donor returns False",
            delete_donor(999) is False,
        )

    finally:
        connection.set_db_path(original_db_path)

        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    print(
        f"\n{sum(results)} / {len(results)} checks passed"
    )


if __name__ == "__main__":
    _demo()
