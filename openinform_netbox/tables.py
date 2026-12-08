import django_tables2 as tables
from netbox.tables import NetBoxTable
from netbox.tables.columns import BooleanColumn, ChoiceFieldColumn

from .models import ControllerDevice, OpenInformController


class OpenInformControllerTable(NetBoxTable):
    name = tables.Column(linkify=True)
    enabled = BooleanColumn()
    last_sync_status = ChoiceFieldColumn()
    last_sync_at = tables.DateTimeColumn()

    class Meta(NetBoxTable.Meta):
        model = OpenInformController
        fields = (
            "pk",
            "id",
            "name",
            "base_url",
            "enabled",
            "last_sync_status",
            "last_sync_at",
            "last_device_count",
            "last_database_connected",
            "last_sync_error",
        )
        default_columns = (
            "pk",
            "name",
            "base_url",
            "enabled",
            "last_sync_status",
            "last_sync_at",
            "last_device_count",
        )


class ControllerDeviceTable(NetBoxTable):
    display_name = tables.Column(linkify=True, verbose_name="Name")
    controller = tables.Column(linkify=True)
    formatted_mac = tables.Column(verbose_name="MAC address")
    netbox_device = tables.Column(linkify=True)
    last_seen_at = tables.DateTimeColumn()
    last_inform_at = tables.DateTimeColumn()
    actions = None

    class Meta(NetBoxTable.Meta):
        model = ControllerDevice
        fields = (
            "pk",
            "id",
            "display_name",
            "controller",
            "formatted_mac",
            "model_display",
            "firmware_version",
            "ip_address",
            "state",
            "netbox_device",
            "match_error",
            "last_inform_at",
            "last_seen_at",
        )
        default_columns = (
            "display_name",
            "controller",
            "formatted_mac",
            "model_display",
            "state",
            "netbox_device",
            "last_inform_at",
        )
