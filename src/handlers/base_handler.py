from src.utils.request_helpers import (
    parse_json_body,
    check_content_type,
    build_http_response,
    format_service_result,
)
from src.utils.pagination import parse_pagination_params


class BaseHandler:
    def __init__(self, service):
        self.service = service

    def _parse_and_validate_body(self, request):
        if not check_content_type(request):
            return None, build_http_response(
                415, {"success": False, "error": "Unsupported media type"}
            )
        body, err = parse_json_body(request)
        if err:
            return None, build_http_response(400, {"success": False, "error": err})
        return body, None

    def _handle_service_result(self, result):
        return format_service_result(result)

    def _get_pagination(self, request):
        return parse_pagination_params(request.params)
