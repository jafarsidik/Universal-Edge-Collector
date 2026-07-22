from pydantic import BaseModel


class CollectorConfig(BaseModel):
    cloud_url: str = ""
    enrollment_token: str = ""
    collector_id: str = ""
    jwt_token: str = ""
    heartbeat_interval: int = 30
    plugin_path: str = "plugins"
    log_level: str = "INFO"
