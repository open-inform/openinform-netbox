from netbox.api.serializers import NetBoxModelSerializer
from rest_framework import serializers

from openinform_netbox.models import ControllerDevice, OpenInformController


class OpenInformControllerSerializer(NetBoxModelSerializer):
    api_token = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = OpenInformController
        fields = (
            "id",
            "url",
            "display",
            "name",
            "base_url",
            "api_token",
            "verify_tls",
            "request_timeout",
            "enabled",
            "last_sync_at",
            "last_sync_status",
            "last_sync_error",
            "last_device_count",
            "last_database_connected",
            "last_database_provider",
            "created",
            "last_updated",
            "custom_fields",
            "tags",
        )
        brief_fields = ("id", "url", "display", "name")
        read_only_fields = (
            "last_sync_at",
            "last_sync_status",
            "last_sync_error",
            "last_device_count",
            "last_database_connected",
            "last_database_provider",
        )

    def validate(self, attrs):
        attrs = super().validate(attrs)
        token = attrs.get("api_token")
        if self.instance is None and not token:
            raise serializers.ValidationError({"api_token": "An API token is required."})
        return attrs

    def update(self, instance, validated_data):
        if not validated_data.get("api_token"):
            validated_data.pop("api_token", None)
        return super().update(instance, validated_data)


class ControllerDeviceSerializer(NetBoxModelSerializer):
    controller = OpenInformControllerSerializer(nested=True, read_only=True)
    display_name = serializers.ReadOnlyField()
    formatted_mac = serializers.ReadOnlyField()
    openinform_id = serializers.ReadOnlyField()

    class Meta:
        model = ControllerDevice
        fields = (
            "id",
            "url",
            "display",
            "controller",
            "controller_device_id",
            "mac",
            "formatted_mac",
            "name",
            "display_name",
            "model",
            "model_display",
            "firmware_version",
            "ip_address",
            "state",
            "adopted_at",
            "last_inform_at",
            "last_seen_at",
            "netbox_device",
            "openinform_id",
            "match_error",
            "created",
            "last_updated",
            "custom_fields",
            "tags",
        )
        brief_fields = ("id", "url", "display", "mac", "display_name")
