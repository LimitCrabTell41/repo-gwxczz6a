import json
from src.utils.request_helpers import (
    parse_json_body,
    check_content_type,
    build_http_response,
    format_service_result,
)


class MockRequest:
    def __init__(self, body=None, headers=None):
        self.body = body
        self.headers = headers or {}


class TestParseJsonBody:
    def test_valid_json_string(self):
        request = MockRequest(body='{"key": "value"}')
        body, err = parse_json_body(request)
        assert body == {"key": "value"}
        assert err is None

    def test_dict_body(self):
        request = MockRequest(body={"key": "value"})
        body, err = parse_json_body(request)
        assert body == {"key": "value"}
        assert err is None

    def test_invalid_json(self):
        request = MockRequest(body="not json")
        body, err = parse_json_body(request)
        assert body is None
        assert err == "Invalid JSON body"


class TestCheckContentType:
    def test_valid_content_type(self):
        request = MockRequest(headers={"Content-Type": "application/json"})
        assert check_content_type(request) is True

    def test_invalid_content_type(self):
        request = MockRequest(headers={"Content-Type": "text/plain"})
        assert check_content_type(request) is False


class TestBuildHttpResponse:
    def test_builds_response(self):
        result = build_http_response(200, {"success": True})
        assert result["status_code"] == 200
        assert result["headers"] == {"Content-Type": "application/json"}
        assert json.loads(result["body"]) == {"success": True}


class TestFormatServiceResult:
    def test_success_result(self):
        result = format_service_result({"success": True, "data": {"id": 1}, "code": 200})
        assert result["status_code"] == 200
        body = json.loads(result["body"])
        assert body["success"] is True
        assert body["data"] == {"id": 1}

    def test_error_result(self):
        result = format_service_result({"success": False, "error": "Not found", "code": 404})
        assert result["status_code"] == 404
        body = json.loads(result["body"])
        assert body["success"] is False
        assert body["error"] == "Not found"
