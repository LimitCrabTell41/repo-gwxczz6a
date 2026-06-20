from src.handlers.base_handler import BaseHandler


class UserHandler(BaseHandler):
    def handle_create(self, request):
        body, error_response = self._parse_and_validate_body(request)
        if error_response:
            return error_response
        return self._handle_service_result(self.service.create_user(body))

    def handle_update(self, request, user_id):
        body, error_response = self._parse_and_validate_body(request)
        if error_response:
            return error_response
        return self._handle_service_result(self.service.update_user(user_id, body))

    def handle_get(self, request, user_id):
        return self._handle_service_result(self.service.get_user(user_id))

    def handle_delete(self, request, user_id):
        return self._handle_service_result(self.service.delete_user(user_id))

    def handle_list(self, request):
        page, per_page = self._get_pagination(request)
        return self._handle_service_result(self.service.list_users(page=page, per_page=per_page))
