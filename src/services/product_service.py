import logging

from src.utils.validators import validate_string, validate_number, validate_pattern, SKU_PATTERN
from src.utils.responses import error_response, success_response, server_error_response, not_found_response
from src.utils.timestamps import add_timestamps
from src.utils.service_base import BaseService

logger = logging.getLogger(__name__)


class ProductService(BaseService):
    collection_name = "products"
    entity_name = "Product"

    def create_product(self, data):
        name, err = validate_string(data.get("name"), "Name", min_length=2, max_length=100)
        if err:
            return error_response(err)

        price, err = validate_number(data.get("price"), "Price", min_value=0)
        if err:
            return error_response(err)

        sku, err = validate_pattern(data.get("sku"), "SKU", SKU_PATTERN, error_msg="Invalid SKU format")
        if err:
            return error_response(err)

        description, err = validate_string(
            data.get("description"), "Description", max_length=1000, required=False
        )
        if err:
            return error_response(err)

        try:
            record = add_timestamps({
                "name": name,
                "price": price,
                "sku": sku,
                "description": description,
            })
            product = self.db.insert(self.collection_name, record)
            logger.info(f"Product created successfully: {product['id']}")
            return success_response(product, code=201)
        except Exception as e:
            logger.error(f"Failed to create product: {str(e)}")
            return server_error_response()

    def update_product(self, product_id, data):
        name, err = validate_string(data.get("name"), "Name", min_length=2, max_length=100, required=False)
        if err:
            return error_response(err)

        price, err = validate_number(data.get("price"), "Price", min_value=0, required=False)
        if err:
            return error_response(err)

        sku, err = validate_pattern(
            data.get("sku"), "SKU", SKU_PATTERN, required=False, error_msg="Invalid SKU format"
        )
        if err:
            return error_response(err)

        try:
            update_data = {}
            for k, v in data.items():
                if isinstance(v, str) and v.strip():
                    update_data[k] = v.strip()
                elif not isinstance(v, str) and v is not None:
                    update_data[k] = v
            update_data = add_timestamps(update_data, created=False)
            product = self.db.update(self.collection_name, product_id, update_data)
            if not product:
                return not_found_response(self.entity_name)
            logger.info(f"Product updated successfully: {product_id}")
            return success_response(product)
        except Exception as e:
            logger.error(f"Failed to update product: {str(e)}")
            return server_error_response()

    def get_product(self, product_id):
        return self.get_one(product_id)

    def delete_product(self, product_id):
        return self.delete_one(product_id)

    def list_products(self, page=1, per_page=20):
        return self.list_many(page, per_page)
