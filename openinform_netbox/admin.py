from django.contrib import admin

from .forms import OpenInformControllerForm
from .models import ControllerDevice, OpenInformController


@admin.register(OpenInformController)
class OpenInformControllerAdmin(admin.ModelAdmin):
    form = OpenInformControllerForm
    list_display = (
        "name",
        "base_url",
        "enabled",
        "last_sync_status",
        "last_sync_at",
        "last_device_count",
    )
    list_filter = ("enabled", "last_sync_status")
    search_fields = ("name", "base_url")
    readonly_fields = (
        "last_sync_at",
        "last_sync_status",
        "last_sync_error",
        "last_device_count",
        "last_database_connected",
        "last_database_provider",
    )
    fieldsets = (
        ("Controller", {"fields": ("name", "base_url", "api_token", "enabled")}),
        ("Connection", {"fields": ("verify_tls", "request_timeout")}),
        ("Synchronization", {"fields": readonly_fields}),
    )


@admin.register(ControllerDevice)
class ControllerDeviceAdmin(admin.ModelAdmin):
    list_display = (
        "display_name",
        "controller",
        "formatted_mac",
        "state",
        "netbox_device",
        "last_seen_at",
    )
    list_filter = ("controller", "state")
    search_fields = ("name", "mac", "model", "model_display")
    readonly_fields = (
        "controller",
        "controller_device_id",
        "mac",
        "name",
        "model",
        "model_display",
        "firmware_version",
        "ip_address",
        "state",
        "adopted_at",
        "last_inform_at",
        "last_seen_at",
        "netbox_device",
        "match_error",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
