import logging

from src.utils.responses import (
    not_found_response,
    paginated_response,
    server_error_response,
    success_response,
)
from src.utils.pagination import normalize_pagination

logger = logging.getLogger(__name__)


class BaseService:
    collection_name = None
    entity_name = None

    def __init__(self, db_connection):
        self.db = db_connection

    def get_one(self, entity_id):
        try:
            entity = self.db.find_one(self.collection_name, entity_id)
            if not entity:
                return not_found_response(self.entity_name)
            logger.info(f"{self.entity_name} retrieved successfully: {entity_id}")
            return success_response(entity)
        except Exception as e:
            logger.error(f"Failed to get {self.entity_name.lower()}: {str(e)}")
            return server_error_response()

    def delete_one(self, entity_id):
        try:
            result = self.db.delete(self.collection_name, entity_id)
            if not result:
                return not_found_response(self.entity_name)
            logger.info(f"{self.entity_name} deleted successfully: {entity_id}")
            return success_response({"deleted": True})
        except Exception as e:
            logger.error(f"Failed to delete {self.entity_name.lower()}: {str(e)}")
            return server_error_response()

    def list_many(self, page=1, per_page=20):
        page, per_page, offset = normalize_pagination(page, per_page)
        try:
            entities = self.db.find_many(self.collection_name, limit=per_page, offset=offset)
            total = self.db.count(self.collection_name)
            logger.info(f"Listed {len(entities)} {self.collection_name} (page {page})")
            return paginated_response(entities, page, per_page, total)
        except Exception as e:
            logger.error(f"Failed to list {self.collection_name}: {str(e)}")
            return server_error_response()
