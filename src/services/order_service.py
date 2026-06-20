import logging

from src.utils.validators import validate_email, validate_phone, validate_string
from src.utils.responses import error_response, success_response, server_error_response, not_found_response
from src.utils.timestamps import add_timestamps
from src.utils.service_base import BaseService

logger = logging.getLogger(__name__)


class OrderService(BaseService):
    collection_name = "orders"
    entity_name = "Order"

    def create_order(self, data):
        email, err = validate_email(data.get("email"))
        if err:
            return error_response(err)

        items = data.get("items", [])
        if not items:
            return error_response("Order must have at least one item")

        address, err = validate_string(
            data.get("shipping_address"), "Address", min_length=10, max_length=500
        )
        if err:
            return error_response(err)

        phone, err = validate_phone(data.get("phone"))
        if err:
            return error_response(err)

        total = sum(item.get("price", 0) * item.get("quantity", 1) for item in items)

        try:
            record = add_timestamps({
                "email": email,
                "items": items,
                "shipping_address": address,
                "phone": phone,
                "total": total,
                "status": "pending",
            })
            order = self.db.insert(self.collection_name, record)
            logger.info(f"Order created successfully: {order['id']}")
            return success_response(order, code=201)
        except Exception as e:
            logger.error(f"Failed to create order: {str(e)}")
            return server_error_response()

    def update_order(self, order_id, data):
        email, err = validate_email(data.get("email"), required=False)
        if err:
            return error_response(err)

        phone, err = validate_phone(data.get("phone"))
        if err:
            return error_response(err)

        address, err = validate_string(
            data.get("shipping_address"), "Address", min_length=10, max_length=500, required=False
        )
        if err:
            return error_response(err)

        try:
            update_data = {}
            for k, v in data.items():
                if isinstance(v, str) and v.strip():
                    update_data[k] = v.strip()
                elif not isinstance(v, str) and v:
                    update_data[k] = v
            update_data = add_timestamps(update_data, created=False)
            order = self.db.update(self.collection_name, order_id, update_data)
            if not order:
                return not_found_response(self.entity_name)
            logger.info(f"Order updated successfully: {order_id}")
            return success_response(order)
        except Exception as e:
            logger.error(f"Failed to update order: {str(e)}")
            return server_error_response()

    def get_order(self, order_id):
        return self.get_one(order_id)

    def delete_order(self, order_id):
        return self.delete_one(order_id)

    def list_orders(self, page=1, per_page=20):
        return self.list_many(page, per_page)
