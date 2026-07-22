"""Plugin decorators for registration and metadata."""


def plugin_metadata(
    name: str,
    vendor: str,
    category: str,
    version: str = "0.1.0",
    description: str = "",
):
    """Decorator to attach metadata to a plugin class.

    Usage:
        @plugin_metadata(
            name="custom_firewall",
            vendor="myvendor",
            category="firewall",
            version="1.0.0",
        )
        class MyPlugin(PluginBase):
            ...
    """

    def decorator(cls):
        cls._plugin_name = name
        cls._plugin_vendor = vendor
        cls._plugin_category = category
        cls._plugin_version = version
        cls._plugin_description = description
        return cls

    return decorator
