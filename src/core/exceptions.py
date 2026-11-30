"""
 Writer: Ayman Mohamed
"""

class ValidationError(Exception):
    """Raised when a validation error occurs."""

    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


if __name__ == "__main__":
    # Example usage of ValidationError
    try:
        raise ValidationError("Invalid input", field="username")
    except ValidationError as e:
        print(f"Validation error occurred: {e}, Field: {e.field}")
