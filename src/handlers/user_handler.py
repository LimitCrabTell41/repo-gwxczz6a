import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class UserHandler:
    def __init__(self, user_service):
        self.service = user_service

    def handle_create(self, request):
        # Parse request body
        try:
            body = json.loads(request.body) if isinstance(request.body, str) else request.body
        except (json.JSONDecodeError, AttributeError):
            return {
                "status_code": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"success": False, "error": "Invalid JSON body"}),
            }

        # Check content type
        content_type = request.headers.get("Content-Type", "")
        if "application/json" not in content_type:
            return {
                "status_code": 415,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"success": False, "error": "Unsupported media type"}),
            }

        result = self.service.create_user(body)

        return {
            "status_code": result["code"],
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"success": result["success"], "data": result.get("data"), "error": result.get("error")}),
        }

    def handle_update(self, request, user_id):
        # Parse request body
        try:
            body = json.loads(request.body) if isinstance(request.body, str) else request.body
        except (json.JSONDecodeError, AttributeError):
            return {
                "status_code": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"success": False, "error": "Invalid JSON body"}),
            }

        # Check content type
        content_type = request.headers.get("Content-Type", "")
        if "application/json" not in content_type:
            return {
                "status_code": 415,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"success": False, "error": "Unsupported media type"}),
            }

        result = self.service.update_user(user_id, body)

        return {
            "status_code": result["code"],
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"success": result["success"], "data": result.get("data"), "error": result.get("error")}),
        }

    def handle_get(self, request, user_id):
        result = self.service.get_user(user_id)

        return {
            "status_code": result["code"],
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"success": result["success"], "data": result.get("data"), "error": result.get("error")}),
        }

    def handle_delete(self, request, user_id):
        result = self.service.delete_user(user_id)

        return {
            "status_code": result["code"],
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"success": result["success"], "data": result.get("data"), "error": result.get("error")}),
        }

    def handle_list(self, request):
        # Parse pagination params
        try:
            page = int(request.params.get("page", 1))
        except (ValueError, AttributeError):
            page = 1
        try:
            per_page = int(request.params.get("per_page", 20))
        except (ValueError, AttributeError):
            per_page = 20

        result = self.service.list_users(page=page, per_page=per_page)

        return {
            "status_code": result["code"],
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "success": result["success"],
                "data": result.get("data"),
                "pagination": result.get("pagination"),
                "error": result.get("error"),
            }),
        }
