import re
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class OrderService:
    def __init__(self, db_connection):
        self.db = db_connection

    def create_order(self, data):
        # Validate email
        email = data.get("email", "").strip()
        if not email:
            return {"success": False, "error": "Email is required", "code": 400}
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, email):
            return {"success": False, "error": "Invalid email format", "code": 400}

        # Validate items
        items = data.get("items", [])
        if not items:
            return {"success": False, "error": "Order must have at least one item", "code": 400}

        # Validate shipping address
        address = data.get("shipping_address", "").strip()
        if not address:
            return {"success": False, "error": "Shipping address is required", "code": 400}
        if len(address) < 10 or len(address) > 500:
            return {"success": False, "error": "Address must be between 10 and 500 characters", "code": 400}

        # Validate phone
        phone = data.get("phone", "").strip()
        if phone:
            phone_pattern = r"^\+?[1-9]\d{1,14}$"
            if not re.match(phone_pattern, phone):
                return {"success": False, "error": "Invalid phone number format", "code": 400}

        # Calculate total
        total = sum(item.get("price", 0) * item.get("quantity", 1) for item in items)

        try:
            order = self.db.insert("orders", {
                "email": email,
                "items": items,
                "shipping_address": address,
                "phone": phone,
                "total": total,
                "status": "pending",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })
            logger.info(f"Order created successfully: {order['id']}")
            return {"success": True, "data": order, "code": 201}
        except Exception as e:
            logger.error(f"Failed to create order: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def update_order(self, order_id, data):
        # Validate email if provided
        email = data.get("email", "").strip()
        if email:
            email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
            if not re.match(email_pattern, email):
                return {"success": False, "error": "Invalid email format", "code": 400}

        # Validate phone if provided
        phone = data.get("phone", "").strip()
        if phone:
            phone_pattern = r"^\+?[1-9]\d{1,14}$"
            if not re.match(phone_pattern, phone):
                return {"success": False, "error": "Invalid phone number format", "code": 400}

        # Validate address if provided
        address = data.get("shipping_address", "").strip()
        if address:
            if len(address) < 10 or len(address) > 500:
                return {"success": False, "error": "Address must be between 10 and 500 characters", "code": 400}

        try:
            update_data = {}
            for k, v in data.items():
                if isinstance(v, str) and v.strip():
                    update_data[k] = v.strip()
                elif not isinstance(v, str) and v:
                    update_data[k] = v
            update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            order = self.db.update("orders", order_id, update_data)
            if not order:
                return {"success": False, "error": "Order not found", "code": 404}
            logger.info(f"Order updated successfully: {order_id}")
            return {"success": True, "data": order, "code": 200}
        except Exception as e:
            logger.error(f"Failed to update order: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def get_order(self, order_id):
        try:
            order = self.db.find_one("orders", order_id)
            if not order:
                return {"success": False, "error": "Order not found", "code": 404}
            logger.info(f"Order retrieved successfully: {order_id}")
            return {"success": True, "data": order, "code": 200}
        except Exception as e:
            logger.error(f"Failed to get order: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def delete_order(self, order_id):
        try:
            result = self.db.delete("orders", order_id)
            if not result:
                return {"success": False, "error": "Order not found", "code": 404}
            logger.info(f"Order deleted successfully: {order_id}")
            return {"success": True, "data": {"deleted": True}, "code": 200}
        except Exception as e:
            logger.error(f"Failed to delete order: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def list_orders(self, page=1, per_page=20):
        # Pagination validation
        if not isinstance(page, int) or page < 1:
            page = 1
        if not isinstance(per_page, int) or per_page < 1:
            per_page = 20
        if per_page > 100:
            per_page = 100

        try:
            offset = (page - 1) * per_page
            orders = self.db.find_many("orders", limit=per_page, offset=offset)
            total = self.db.count("orders")
            logger.info(f"Listed {len(orders)} orders (page {page})")
            return {
                "success": True,
                "data": orders,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "total_pages": (total + per_page - 1) // per_page,
                },
                "code": 200,
            }
        except Exception as e:
            logger.error(f"Failed to list orders: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}
