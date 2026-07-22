import logging

logger = logging.getLogger(__name__)


class Lifecycle:

    def startup(self) -> None:
        logger.info("Starting Universal Edge Collector")

    def shutdown(self) -> None:
        logger.info("Stopping Universal Edge Collector")
