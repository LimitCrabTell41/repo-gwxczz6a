def success_response(data, code=200):
    return {"success": True, "data": data, "code": code}


def error_response(error, code=400):
    return {"success": False, "error": error, "code": code}


def not_found_response(entity_name):
    return {"success": False, "error": f"{entity_name} not found", "code": 404}


def server_error_response():
    return {"success": False, "error": "Internal server error", "code": 500}


def paginated_response(data, page, per_page, total):
    return {
        "success": True,
        "data": data,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": (total + per_page - 1) // per_page,
        },
        "code": 200,
    }
