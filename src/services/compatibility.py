"""
Writer: Moaaz Sabry

Writer: Ayman Mohammed

Blood Bank Compatibility Module.

This module defines the blood type compatibility rules between recipients and donors , ensuring that rare types like O- 
are always prioritized last for emergency use 

"""


from ..core import BloodType, validate_blood_type

COMPATIBILITY_MAP = {
    BloodType.A_NEGATIVE: [BloodType.A_NEGATIVE, BloodType.O_NEGATIVE],
    
    BloodType.A_POSITIVE: [BloodType.A_POSITIVE, BloodType.A_NEGATIVE,
                            BloodType.O_POSITIVE, BloodType.O_NEGATIVE],
    
    BloodType.B_NEGATIVE: [BloodType.B_NEGATIVE, BloodType.O_NEGATIVE],
    
    BloodType.B_POSITIVE: [BloodType.B_POSITIVE, BloodType.B_NEGATIVE,
                            BloodType.O_POSITIVE, BloodType.O_NEGATIVE],
    
    BloodType.AB_NEGATIVE: [BloodType.AB_NEGATIVE, BloodType.A_NEGATIVE, 
                            BloodType.B_NEGATIVE, BloodType.O_NEGATIVE],
    
    BloodType.AB_POSITIVE: [BloodType.AB_POSITIVE, BloodType.AB_NEGATIVE, 
                            BloodType.A_POSITIVE, BloodType.A_NEGATIVE, 
                            BloodType.B_POSITIVE, BloodType.B_NEGATIVE,
                              BloodType.O_POSITIVE, BloodType.O_NEGATIVE],
    
    BloodType.O_NEGATIVE: [BloodType.O_NEGATIVE],
    
    BloodType.O_POSITIVE: [BloodType.O_POSITIVE, BloodType.O_NEGATIVE],
}


def compatible_donor_types(blood_type: BloodType | str) -> list[BloodType]:
    """return ordered list of compatible donor blood types for a recipient."""
    """ Raise ValidateError if blood_type is not a valid BloodType or string representation of a BloodType."""

    if isinstance(blood_type, str):
        blood_type = validate_blood_type(blood_type)

    return COMPATIBILITY_MAP.get(blood_type, [])


def can_receive(blood_type: BloodType | str, donor_blood_type: BloodType | str) -> bool:
    """return True if recipient can safely receive blood from donor."""
    if isinstance(donor_blood_type, str):
        donor_blood_type = validate_blood_type(donor_blood_type)

    return donor_blood_type in compatible_donor_types(blood_type)

