"""
Writer: Moaaz Sabry
Writer: Ayman Mohammed

Match a blood request with available blood units based on compatibility rules 
and urgency, returning a list of matching units to issue.

"""

from src.core import BloodType, validate_blood_type
from src.services.compatibility import compatible_donor_types


def match_request_to_units(request, available_units):

    compatible_types = compatible_donor_types(request.blood_type)
    
    valid_units = []
    for unit in available_units:
        unit_blood_type = (
            unit.blood_type
            if isinstance(unit.blood_type, BloodType)
            else validate_blood_type(unit.blood_type)
        )
        if unit_blood_type in compatible_types and unit.status == "available":
            valid_units.append(unit)
            
    valid_units.sort(key=lambda u: u.expiry_date)
    
    needed_count = request.remaining()
    selected_units = valid_units[:needed_count]
    
    return selected_units