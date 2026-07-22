import logging

from uac.config.manager import ConfigManager
from uac.config.models import CollectorConfig
from uac.lifecycle import Lifecycle
from uac.registry.service import RegistryService
from uac.version import __version__

logger = logging.getLogger(__name__)


class CollectorApplication:

    def __init__(self):

        self.lifecycle = Lifecycle()

        self.config = ConfigManager()

    def start(self):

        logger.info(
            f"Universal Edge Collector v{__version__}"
        )

        self.lifecycle.startup()

        config = CollectorConfig(
            cloud_url="",
            enrollment_token="",
            collector_id=""
        )

        self.config.save(config)

        loaded = self.config.load()
        registry = RegistryService()

        result = registry.enroll(

            cloud_url="http://127.0.0.1:17821/",

            token="ABC-123456"

        )

        logger.info(loaded)

        logger.info("Collector Ready")
        logger.info(result)

        self.run()

    def run(self):

        try:

            while True:
                pass

        except KeyboardInterrupt:

            self.stop()

    def stop(self):

        self.lifecycle.shutdown()
