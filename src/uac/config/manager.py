from uac.config.database import Database
from uac.config.models import CollectorConfig


class ConfigManager:

    def __init__(self) -> None:
        self.db = Database()
        self.db.initialize()

    def save(self, config: CollectorConfig) -> None:
        conn = self.db.connect()
        cursor = conn.cursor()
        data = config.model_dump()
        for key, value in data.items():
            cursor.execute("""
            INSERT OR REPLACE INTO settings(key,value)
            VALUES (?,?)
            """, (key, str(value)))
        conn.commit()
        conn.close()

    def load(self) -> CollectorConfig:
        conn = self.db.connect()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT key,value
        FROM settings
        """)
        rows = cursor.fetchall()
        conn.close()
        data: dict[str, str | int] = {}
        for key, value in rows:
            data[key] = value
        if "heartbeat_interval" in data:
            data["heartbeat_interval"] = int(data["heartbeat_interval"])
        return CollectorConfig.model_validate(data)
