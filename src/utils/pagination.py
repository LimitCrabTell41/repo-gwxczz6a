DEFAULT_PAGE = 1
DEFAULT_PER_PAGE = 20
MAX_PER_PAGE = 100


def normalize_pagination(page=1, per_page=20):
    if not isinstance(page, int) or page < 1:
        page = DEFAULT_PAGE
    if not isinstance(per_page, int) or per_page < 1:
        per_page = DEFAULT_PER_PAGE
    if per_page > MAX_PER_PAGE:
        per_page = MAX_PER_PAGE
    offset = (page - 1) * per_page
    return page, per_page, offset


def parse_pagination_params(params):
    try:
        page = int(params.get("page", 1))
    except (ValueError, AttributeError):
        page = DEFAULT_PAGE
    try:
        per_page = int(params.get("per_page", 20))
    except (ValueError, AttributeError):
        per_page = DEFAULT_PER_PAGE
    return page, per_page
