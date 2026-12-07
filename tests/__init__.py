import sys
import types

try:
    import netbox.plugins  # noqa: F401
except ModuleNotFoundError:
    netbox = types.ModuleType("netbox")
    plugins = types.ModuleType("netbox.plugins")

    class PluginConfig:
        pass

    plugins.PluginConfig = PluginConfig
    netbox.plugins = plugins
    sys.modules["netbox"] = netbox
    sys.modules["netbox.plugins"] = plugins
