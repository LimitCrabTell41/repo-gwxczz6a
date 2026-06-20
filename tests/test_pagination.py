from src.utils.pagination import normalize_pagination, parse_pagination_params


class TestNormalizePagination:
    def test_defaults(self):
        page, per_page, offset = normalize_pagination()
        assert page == 1
        assert per_page == 20
        assert offset == 0

    def test_custom_values(self):
        page, per_page, offset = normalize_pagination(3, 10)
        assert page == 3
        assert per_page == 10
        assert offset == 20

    def test_invalid_page(self):
        page, per_page, offset = normalize_pagination(-1, 20)
        assert page == 1
        assert offset == 0

    def test_max_per_page(self):
        page, per_page, offset = normalize_pagination(1, 200)
        assert per_page == 100


class TestParsePaginationParams:
    def test_valid_params(self):
        page, per_page = parse_pagination_params({"page": "2", "per_page": "10"})
        assert page == 2
        assert per_page == 10

    def test_invalid_params(self):
        page, per_page = parse_pagination_params({"page": "abc"})
        assert page == 1
        assert per_page == 20
