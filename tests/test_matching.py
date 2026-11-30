from src.models.request import Request
from src.services.matching_service import match_request_to_units


class MockBloodUnit:    #For testing
    def __init__(self, id, blood_type, status, expiry_date):
        self.id = id
        self.blood_type = blood_type
        self.status = status
        self.expiry_date = expiry_date


def test_match_request_to_units_success():
    #Create a blood request for o+ requiring 2 units from caior hospital 
    req = Request(
        id=1,
        hospital="Cairo Hospital",
        blood_type="O+",
        units=2,
        status="pending"
    )

    #Create units available in inventory 
    units = [
        MockBloodUnit(id=101, blood_type="O-", status="available", expiry_date="2026-12-10"), # Compatible (FIFO first)
        MockBloodUnit(id=102, blood_type="O+", status="available", expiry_date="2026-12-15"), # Compatible
        MockBloodUnit(id=103, blood_type="A+", status="available", expiry_date="2026-12-05"), # Not compatible with O+
        MockBloodUnit(id=104, blood_type="O+", status="issued", expiry_date="2026-12-01"),    # Already issued (not available)
    ]

    #Run the match request function
    matched = match_request_to_units(req, units)

    #We expect exactly 2 units, sorted by expiry date
    assert len(matched) == 2
    assert matched[0].id == 101  # O- comes first due to FIFO/expiry sorting
    assert matched[1].id == 102  # O+ comes second