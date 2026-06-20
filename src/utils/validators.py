import re

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
PHONE_PATTERN = re.compile(r"^\+?[1-9]\d{1,14}$")
SKU_PATTERN = re.compile(r"^[A-Z0-9]{3,20}$")


def validate_email(email, required=True):
    email = (email or "").strip()
    if not email:
        if required:
            return None, "Email is required"
        return "", None
    if not EMAIL_PATTERN.match(email):
        return None, "Invalid email format"
    return email, None


def validate_phone(phone, required=False):
    phone = (phone or "").strip()
    if not phone:
        if required:
            return None, "Phone is required"
        return "", None
    if not PHONE_PATTERN.match(phone):
        return None, "Invalid phone number format"
    return phone, None


def validate_string(value, field_name, min_length=None, max_length=None, required=True):
    value = (value or "").strip()
    if not value:
        if required:
            return None, f"{field_name} is required"
        return "", None
    if min_length is not None and len(value) < min_length:
        return None, f"{field_name} must be between {min_length} and {max_length} characters"
    if max_length is not None and len(value) > max_length:
        if min_length is not None:
            return None, f"{field_name} must be between {min_length} and {max_length} characters"
        return None, f"{field_name} must be under {max_length} characters"
    return value, None


def validate_pattern(value, field_name, pattern, required=True, error_msg=None):
    value = (value or "").strip()
    if not value:
        if required:
            return None, f"{field_name} is required"
        return "", None
    if not pattern.match(value):
        return None, error_msg or f"Invalid {field_name} format"
    return value, None


def validate_number(value, field_name, min_value=None, required=True):
    if value is None:
        if required:
            return None, f"{field_name} is required"
        return None, None
    if not isinstance(value, (int, float)):
        return None, f"{field_name} must be a number"
    if min_value is not None and value < min_value:
        return None, f"{field_name} must be a non-negative number"
    return value, None
