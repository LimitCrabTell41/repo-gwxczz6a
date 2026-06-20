import json


def parse_json_body(request):
    try:
        body = json.loads(request.body) if isinstance(request.body, str) else request.body
        return body, None
    except (json.JSONDecodeError, AttributeError):
        return None, "Invalid JSON body"


def check_content_type(request, expected="application/json"):
    content_type = request.headers.get("Content-Type", "")
    if expected not in content_type:
        return False
    return True


def build_http_response(status_code, body_dict):
    return {
        "status_code": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body_dict),
    }


def format_service_result(result):
    body = {"success": result["success"]}
    if result.get("data") is not None:
        body["data"] = result["data"]
    if result.get("error") is not None:
        body["error"] = result["error"]
    if result.get("pagination") is not None:
        body["pagination"] = result["pagination"]
    return build_http_response(result["code"], body)
