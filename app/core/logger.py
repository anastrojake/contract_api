import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s | %(request_id)s",
)

logger = logging.getLogger("contract_api")
