import pytest
from src.utils.validators import (
    validate_email,
    validate_phone,
    validate_string,
    validate_pattern,
    validate_number,
    SKU_PATTERN,
)


class TestValidateEmail:
    def test_valid_email(self):
        value, err = validate_email("user@example.com")
        assert value == "user@example.com"
        assert err is None

    def test_empty_email_required(self):
        value, err = validate_email("")
        assert value is None
        assert err == "Email is required"

    def test_empty_email_not_required(self):
        value, err = validate_email("", required=False)
        assert value == ""
        assert err is None

    def test_invalid_email(self):
        value, err = validate_email("not-an-email")
        assert value is None
        assert err == "Invalid email format"

    def test_strips_whitespace(self):
        value, err = validate_email("  user@example.com  ")
        assert value == "user@example.com"
        assert err is None


class TestValidatePhone:
    def test_valid_phone(self):
        value, err = validate_phone("+14155551234")
        assert value == "+14155551234"
        assert err is None

    def test_empty_phone_optional(self):
        value, err = validate_phone("")
        assert value == ""
        assert err is None

    def test_invalid_phone(self):
        value, err = validate_phone("abc123")
        assert value is None
        assert err == "Invalid phone number format"


class TestValidateString:
    def test_valid_string(self):
        value, err = validate_string("hello", "Name", min_length=2, max_length=100)
        assert value == "hello"
        assert err is None

    def test_empty_required(self):
        value, err = validate_string("", "Name")
        assert value is None
        assert err == "Name is required"

    def test_too_short(self):
        value, err = validate_string("a", "Name", min_length=2, max_length=100)
        assert value is None
        assert "must be between" in err

    def test_too_long(self):
        value, err = validate_string("x" * 101, "Name", min_length=2, max_length=100)
        assert value is None
        assert "must be between" in err

    def test_max_only_too_long(self):
        value, err = validate_string("x" * 1001, "Description", max_length=1000)
        assert value is None
        assert "must be under" in err


class TestValidatePattern:
    def test_valid_pattern(self):
        value, err = validate_pattern("ABC123", "SKU", SKU_PATTERN)
        assert value == "ABC123"
        assert err is None

    def test_invalid_pattern(self):
        value, err = validate_pattern("abc", "SKU", SKU_PATTERN, error_msg="Invalid SKU format")
        assert value is None
        assert err == "Invalid SKU format"


class TestValidateNumber:
    def test_valid_number(self):
        value, err = validate_number(10.5, "Price", min_value=0)
        assert value == 10.5
        assert err is None

    def test_none_required(self):
        value, err = validate_number(None, "Price")
        assert value is None
        assert err == "Price is required"

    def test_negative(self):
        value, err = validate_number(-1, "Price", min_value=0)
        assert value is None
        assert "non-negative" in err
