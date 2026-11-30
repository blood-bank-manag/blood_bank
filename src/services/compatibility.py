"""
Writer: Moaaz Sabry

Blood Bank Compatibility Module.

This module defines the blood type compatibility rules between recipients and donors , ensuring that rare types like O- 
are always prioritized last for emergency use 

"""


COMPATIBILITY_MAP = {
    "O-": ["O-"],
    "O+": ["O+", "O-"],
    "A-": ["A-", "O-"],
    "A+": ["A+", "A-", "O+", "O-"],
    "B-": ["B-", "O-"],
    "B+": ["B+", "B-", "O+", "O-"],
    "AB-": ["AB-", "A-", "B-", "O-"],
    "AB+": ["AB+", "AB-", "A+", "A-", "B+", "B-", "O+", "O-"],
}


def compatible_donor_types(recipient):
    """return ordered list of compatible donor blood types for a recipient."""
    return COMPATIBILITY_MAP.get(recipient, [])


def can_receive(recipient, donor):
    """return True if recipient can safely receive blood from donor."""
    return donor in compatible_donor_types(recipient)

