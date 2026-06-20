import re
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, db_connection):
        self.db = db_connection

    def create_user(self, data):
        # Validate email
        email = data.get("email", "").strip()
        if not email:
            return {"success": False, "error": "Email is required", "code": 400}
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, email):
            return {"success": False, "error": "Invalid email format", "code": 400}

        # Validate name
        name = data.get("name", "").strip()
        if not name:
            return {"success": False, "error": "Name is required", "code": 400}
        if len(name) < 2 or len(name) > 100:
            return {"success": False, "error": "Name must be between 2 and 100 characters", "code": 400}

        # Validate phone (optional)
        phone = data.get("phone", "").strip()
        if phone:
            phone_pattern = r"^\+?[1-9]\d{1,14}$"
            if not re.match(phone_pattern, phone):
                return {"success": False, "error": "Invalid phone number format", "code": 400}

        try:
            user = self.db.insert("users", {
                "email": email,
                "name": name,
                "phone": phone,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })
            logger.info(f"User created successfully: {user['id']}")
            return {"success": True, "data": user, "code": 201}
        except Exception as e:
            logger.error(f"Failed to create user: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def update_user(self, user_id, data):
        # Validate email if provided
        email = data.get("email", "").strip()
        if email:
            email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
            if not re.match(email_pattern, email):
                return {"success": False, "error": "Invalid email format", "code": 400}

        # Validate name if provided
        name = data.get("name", "").strip()
        if name:
            if len(name) < 2 or len(name) > 100:
                return {"success": False, "error": "Name must be between 2 and 100 characters", "code": 400}

        # Validate phone if provided
        phone = data.get("phone", "").strip()
        if phone:
            phone_pattern = r"^\+?[1-9]\d{1,14}$"
            if not re.match(phone_pattern, phone):
                return {"success": False, "error": "Invalid phone number format", "code": 400}

        try:
            update_data = {k: v.strip() for k, v in data.items() if v and v.strip()}
            update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            user = self.db.update("users", user_id, update_data)
            if not user:
                return {"success": False, "error": "User not found", "code": 404}
            logger.info(f"User updated successfully: {user_id}")
            return {"success": True, "data": user, "code": 200}
        except Exception as e:
            logger.error(f"Failed to update user: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def get_user(self, user_id):
        try:
            user = self.db.find_one("users", user_id)
            if not user:
                return {"success": False, "error": "User not found", "code": 404}
            logger.info(f"User retrieved successfully: {user_id}")
            return {"success": True, "data": user, "code": 200}
        except Exception as e:
            logger.error(f"Failed to get user: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def delete_user(self, user_id):
        try:
            result = self.db.delete("users", user_id)
            if not result:
                return {"success": False, "error": "User not found", "code": 404}
            logger.info(f"User deleted successfully: {user_id}")
            return {"success": True, "data": {"deleted": True}, "code": 200}
        except Exception as e:
            logger.error(f"Failed to delete user: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def list_users(self, page=1, per_page=20):
        # Pagination validation
        if not isinstance(page, int) or page < 1:
            page = 1
        if not isinstance(per_page, int) or per_page < 1:
            per_page = 20
        if per_page > 100:
            per_page = 100

        try:
            offset = (page - 1) * per_page
            users = self.db.find_many("users", limit=per_page, offset=offset)
            total = self.db.count("users")
            logger.info(f"Listed {len(users)} users (page {page})")
            return {
                "success": True,
                "data": users,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "total_pages": (total + per_page - 1) // per_page,
                },
                "code": 200,
            }
        except Exception as e:
            logger.error(f"Failed to list users: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}
