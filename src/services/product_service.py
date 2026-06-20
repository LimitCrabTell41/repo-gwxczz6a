import re
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class ProductService:
    def __init__(self, db_connection):
        self.db = db_connection

    def create_product(self, data):
        # Validate name
        name = data.get("name", "").strip()
        if not name:
            return {"success": False, "error": "Name is required", "code": 400}
        if len(name) < 2 or len(name) > 100:
            return {"success": False, "error": "Name must be between 2 and 100 characters", "code": 400}

        # Validate price
        price = data.get("price")
        if price is None:
            return {"success": False, "error": "Price is required", "code": 400}
        if not isinstance(price, (int, float)) or price < 0:
            return {"success": False, "error": "Price must be a non-negative number", "code": 400}

        # Validate SKU
        sku = data.get("sku", "").strip()
        if not sku:
            return {"success": False, "error": "SKU is required", "code": 400}
        sku_pattern = r"^[A-Z0-9]{3,20}$"
        if not re.match(sku_pattern, sku):
            return {"success": False, "error": "Invalid SKU format", "code": 400}

        # Validate description (optional)
        description = data.get("description", "").strip()
        if description and len(description) > 1000:
            return {"success": False, "error": "Description must be under 1000 characters", "code": 400}

        try:
            product = self.db.insert("products", {
                "name": name,
                "price": price,
                "sku": sku,
                "description": description,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })
            logger.info(f"Product created successfully: {product['id']}")
            return {"success": True, "data": product, "code": 201}
        except Exception as e:
            logger.error(f"Failed to create product: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def update_product(self, product_id, data):
        # Validate name if provided
        name = data.get("name", "").strip()
        if name:
            if len(name) < 2 or len(name) > 100:
                return {"success": False, "error": "Name must be between 2 and 100 characters", "code": 400}

        # Validate price if provided
        price = data.get("price")
        if price is not None:
            if not isinstance(price, (int, float)) or price < 0:
                return {"success": False, "error": "Price must be a non-negative number", "code": 400}

        # Validate SKU if provided
        sku = data.get("sku", "").strip()
        if sku:
            sku_pattern = r"^[A-Z0-9]{3,20}$"
            if not re.match(sku_pattern, sku):
                return {"success": False, "error": "Invalid SKU format", "code": 400}

        try:
            update_data = {}
            for k, v in data.items():
                if isinstance(v, str) and v.strip():
                    update_data[k] = v.strip()
                elif not isinstance(v, str) and v is not None:
                    update_data[k] = v
            update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
            product = self.db.update("products", product_id, update_data)
            if not product:
                return {"success": False, "error": "Product not found", "code": 404}
            logger.info(f"Product updated successfully: {product_id}")
            return {"success": True, "data": product, "code": 200}
        except Exception as e:
            logger.error(f"Failed to update product: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def get_product(self, product_id):
        try:
            product = self.db.find_one("products", product_id)
            if not product:
                return {"success": False, "error": "Product not found", "code": 404}
            logger.info(f"Product retrieved successfully: {product_id}")
            return {"success": True, "data": product, "code": 200}
        except Exception as e:
            logger.error(f"Failed to get product: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def delete_product(self, product_id):
        try:
            result = self.db.delete("products", product_id)
            if not result:
                return {"success": False, "error": "Product not found", "code": 404}
            logger.info(f"Product deleted successfully: {product_id}")
            return {"success": True, "data": {"deleted": True}, "code": 200}
        except Exception as e:
            logger.error(f"Failed to delete product: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}

    def list_products(self, page=1, per_page=20):
        # Pagination validation
        if not isinstance(page, int) or page < 1:
            page = 1
        if not isinstance(per_page, int) or per_page < 1:
            per_page = 20
        if per_page > 100:
            per_page = 100

        try:
            offset = (page - 1) * per_page
            products = self.db.find_many("products", limit=per_page, offset=offset)
            total = self.db.count("products")
            logger.info(f"Listed {len(products)} products (page {page})")
            return {
                "success": True,
                "data": products,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "total_pages": (total + per_page - 1) // per_page,
                },
                "code": 200,
            }
        except Exception as e:
            logger.error(f"Failed to list products: {str(e)}")
            return {"success": False, "error": "Internal server error", "code": 500}
