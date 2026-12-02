"""Seed data (section 5.7).  Run with:  python -m db.seed

Wipes the DB and refills it with demo/test data.
Writes directly through the repos (NOT the services), because we need old
dates that the business rules would reject.
"""
import os
from datetime import date, timedelta
from itertools import count

from core.constants import BLOOD_SHELF_LIFE_IN_DAYS, RequestStatus
from db import connection, donors_repo, units_repo, requests_repo

TODAY: date = date.today()
barcode_counter: count = count(1)


# ---------------------------------------------------------------- helpers
def fmt(d: date) -> str:
    """date -> 'YYYY-MM-DD' text (the format stored in the DB)."""
    return d.strftime("%Y-%m-%d")


def ago(days: int) -> str:
    """Text date for 'N days ago'."""
    return fmt(TODAY - timedelta(days=days))


def reset_db() -> None:
    """Delete the old DB file and create an empty one from schema.sql."""
    path = connection.DB_PATH
    if os.path.exists(path):
        os.remove(path)
    connection.init_db()


def add_unit(donor_id: int, blood_type: str, collected_days_ago: int) -> int:
    """Insert one unit. expires = collected + shelf life (rule R2).
    Example: collected 29 days ago -> expires in 6 days."""
    collected = TODAY - timedelta(days=collected_days_ago)
    expires = collected + timedelta(days=BLOOD_SHELF_LIFE_IN_DAYS)
    barcode = f"U-{next(barcode_counter):03d}"
    return units_repo.insert_unit(
        donor_id, blood_type, fmt(collected), fmt(expires), barcode
    )


# ---------------------------------------------------------------- donors
def seed_donors() -> dict[str, int]:
    """8 donors, one per blood type, including the special cases."""
    #        name           type   birth date    kg   phone
    rows: list[tuple[str, str, str, int, str]] = [
        ("Karim M.",  "O-",  "1995-03-15", 78, "01000000001"),  # eligible
        ("Sara",      "A+",  "1998-07-10", 62, "01000000002"),  # 30 days ago -> R1
        ("Omar",      "B+",  "2000-01-20", 48, "01000000003"),  # 48 kg       -> R4
        ("Mona",      "AB+", "1990-09-05", 65, "01000000004"),  # never donated
        ("Ali",       "A-",  "1992-11-11", 80, "01000000005"),
        ("Hana",      "B-",  "1997-02-02", 58, "01000000006"),
        ("Youssef",   "AB-", "1988-06-30", 85, "01000000007"),
        ("Nour",      "O+",  "1999-12-25", 60, "01000000008"),
    ]
    ids: dict[str, int] = {}
    for name, blood, birth, weight, phone in rows:
        ids[name] = donors_repo.add_donor(name, blood, birth, weight, phone)

    # Karim M.: last donation 97 days ago -> "Eligible: 97 days since last"
    donors_repo.update_last_donation(ids["Karim M."], ago(97))
    # Sara: last donation 30 days ago -> "Donated less than 90 days ago"
    donors_repo.update_last_donation(ids["Sara"], ago(30))
    # Omar (48 kg) -> "Donor not eligible"  |  Mona -> no last donation
    return ids


# ---------------------------------------------------------------- units
def seed_units(donors: dict[str, int]) -> list[int]:
    """About 25 units."""
    a_pos_ids: list[int] = []

    # A+ : many (about 18)
    for i in range(18):
        a_pos_ids.append(add_unit(donors["Sara"], "A+", i + 1))

    # O- : only 3  -> shows "Critical stock: O-"  (rule R8, < 5)
    for days in (5, 10, 15):
        add_unit(donors["Karim M."], "O-", days)

    # A- : only 2, expiring in 6 and 10 days -> partial-issue demo
    add_unit(donors["Ali"], "A-", 29)
    add_unit(donors["Ali"], "A-", 25)

    # one unit expiring in 2 days -> expiry warning
    add_unit(donors["Hana"], "B-", 33)

    # one already-expired unit (status stays 'available') -> for the
    # "Remove expired" button and the expiry tests
    add_unit(donors["Omar"], "B+", 40)

    return a_pos_ids


# ---------------------------------------------------------------- requests
def seed_requests(a_pos_ids: list[int]) -> None:
    """3 requests: one urgent, one normal, one fulfilled."""
    # urgent, pending
    requests_repo.create_request("Nile Hosp.", "A-", 3, True)

    # normal, pending
    requests_repo.create_request("City Hosp.", "O+", 2, False)

    # fulfilled: create it, issue the OLDEST A+ unit to it (R5), mark fulfilled
    rid = requests_repo.create_request("University Hosp.", "A+", 1, False)
    requests_repo.mark_issued(a_pos_ids[-1], rid)
    requests_repo.update_status(rid, RequestStatus.FULFILLED.value)


# ---------------------------------------------------------------- main
def main() -> None:
    reset_db()
    donors = seed_donors()
    a_pos_ids = seed_units(donors)
    seed_requests(a_pos_ids)
    print("Seed done.")


if __name__ == "__main__":
    main()