from netbox.plugins import PluginConfig

__version__ = "0.1.0"


class OpenInformNetBoxConfig(PluginConfig):
    name = "openinform_netbox"
    verbose_name = "OpenInform NetBox Plugin"
    description = "Read-only OpenInform controller inventory in NetBox"
    version = __version__
    author = "OpenInform contributors"
    base_url = "openinform"
    min_version = "4.7.0"


config = OpenInformNetBoxConfig
