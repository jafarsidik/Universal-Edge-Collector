# Plugin Development Guide

## Creating a Plugin

### 1. Create Plugin Directory

```
plugins/firewall/myvendor/
├── __init__.py
├── plugin.py
└── models.py
```

### 2. Implement Plugin Class

```python
# plugins/firewall/myvendor/plugin.py
from uac.plugin.base import BasePlugin
from typing import Any

class Plugin(BasePlugin):
    @property
    def name(self) -> str:
        return "myvendor"

    @property
    def vendor(self) -> str:
        return "myvendor"

    @property
    def category(self) -> str:
        return "firewall"

    def configure(self, config: dict[str, Any]) -> None:
        self._host = config.get("host", "")
        self._token = config.get("token", "")

    def collect(self) -> list[dict[str, Any]]:
        # Collect data from your device
        return [
            {
                "source_type": self.category,
                "source_vendor": self.vendor,
                "source_id": self._host,
                "event_type": "traffic",
                "data": {"bytes_in": 1024, "bytes_out": 2048},
            }
        ]
```

### 3. Define Data Models (Optional)

```python
# plugins/firewall/myvendor/models.py
from pydantic import BaseModel

class MyVendorTrafficLog(BaseModel):
    timestamp: str
    src_ip: str
    dst_ip: str
    action: str
```

## Plugin Lifecycle

1. **Discovery** - Loader finds `plugin.py` in plugin directory
2. **Instantiation** - Plugin class is instantiated
3. **Configuration** - `configure()` called with cloud-provided settings
4. **Collection** - `collect()` called on each cycle
5. **Shutdown** - `stop()` called when collector shuts down

## SDK Helpers

```python
from sdk.base import PluginBase, PluginMeta
from sdk.decorators import plugin_metadata

@plugin_metadata(
    name="my_plugin",
    vendor="myvendor",
    category="firewall",
)
class MyPlugin(PluginBase):
    def collect(self):
        event = self.create_event(
            event_type="traffic",
            source_id="device-001",
            data={"bytes": 1024},
        )
        return [event]
```

## Testing

```python
# tests/unit/test_myplugin.py
from plugins.firewall.myvendor.plugin import Plugin

def test_plugin_name():
    p = Plugin()
    assert p.name == "myvendor"

def test_plugin_configure():
    p = Plugin()
    p.configure({"host": "10.0.0.1", "token": "abc"})
    assert p._configured
```
