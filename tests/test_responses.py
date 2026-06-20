from src.utils.responses import (
    success_response,
    error_response,
    not_found_response,
    server_error_response,
    paginated_response,
)


class TestResponses:
    def test_success_response(self):
        result = success_response({"id": 1})
        assert result == {"success": True, "data": {"id": 1}, "code": 200}

    def test_success_response_custom_code(self):
        result = success_response({"id": 1}, code=201)
        assert result == {"success": True, "data": {"id": 1}, "code": 201}

    def test_error_response(self):
        result = error_response("Something went wrong")
        assert result == {"success": False, "error": "Something went wrong", "code": 400}

    def test_not_found_response(self):
        result = not_found_response("User")
        assert result == {"success": False, "error": "User not found", "code": 404}

    def test_server_error_response(self):
        result = server_error_response()
        assert result == {"success": False, "error": "Internal server error", "code": 500}

    def test_paginated_response(self):
        result = paginated_response([{"id": 1}], page=1, per_page=20, total=50)
        assert result["success"] is True
        assert result["data"] == [{"id": 1}]
        assert result["pagination"]["page"] == 1
        assert result["pagination"]["per_page"] == 20
        assert result["pagination"]["total"] == 50
        assert result["pagination"]["total_pages"] == 3
        assert result["code"] == 200
