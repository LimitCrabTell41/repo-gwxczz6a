import logging

from src.utils.validators import validate_email, validate_phone, validate_string
from src.utils.responses import error_response, success_response, server_error_response, not_found_response
from src.utils.timestamps import add_timestamps
from src.utils.service_base import BaseService

logger = logging.getLogger(__name__)


class UserService(BaseService):
    collection_name = "users"
    entity_name = "User"

    def create_user(self, data):
        email, err = validate_email(data.get("email"))
        if err:
            return error_response(err)

        name, err = validate_string(data.get("name"), "Name", min_length=2, max_length=100)
        if err:
            return error_response(err)

        phone, err = validate_phone(data.get("phone"))
        if err:
            return error_response(err)

        try:
            record = add_timestamps({"email": email, "name": name, "phone": phone})
            user = self.db.insert(self.collection_name, record)
            logger.info(f"User created successfully: {user['id']}")
            return success_response(user, code=201)
        except Exception as e:
            logger.error(f"Failed to create user: {str(e)}")
            return server_error_response()

    def update_user(self, user_id, data):
        email, err = validate_email(data.get("email"), required=False)
        if err:
            return error_response(err)

        name, err = validate_string(data.get("name"), "Name", min_length=2, max_length=100, required=False)
        if err:
            return error_response(err)

        phone, err = validate_phone(data.get("phone"))
        if err:
            return error_response(err)

        try:
            update_data = {k: v.strip() for k, v in data.items() if v and v.strip()}
            update_data = add_timestamps(update_data, created=False)
            user = self.db.update(self.collection_name, user_id, update_data)
            if not user:
                return not_found_response(self.entity_name)
            logger.info(f"User updated successfully: {user_id}")
            return success_response(user)
        except Exception as e:
            logger.error(f"Failed to update user: {str(e)}")
            return server_error_response()

    def get_user(self, user_id):
        return self.get_one(user_id)

    def delete_user(self, user_id):
        return self.delete_one(user_id)

    def list_users(self, page=1, per_page=20):
        return self.list_many(page, per_page)
