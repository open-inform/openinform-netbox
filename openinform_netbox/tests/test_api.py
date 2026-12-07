from django.test import TestCase

from openinform_netbox.api.serializers import OpenInformControllerSerializer
from openinform_netbox.models import OpenInformController


class ControllerSerializerTests(TestCase):
    def test_token_is_write_only(self):
        controller = OpenInformController.objects.create(
            name="Controller",
            base_url="https://controller.example",
            api_token="test-token",
        )

        data = OpenInformControllerSerializer(controller, context={"request": None}).data

        self.assertNotIn("api_token", data)
        self.assertNotIn("test-token", str(data))

    def test_token_is_excluded_from_change_log_serialization(self):
        controller = OpenInformController.objects.create(
            name="Controller",
            base_url="https://controller.example",
            api_token="test-token",
        )

        data = controller.serialize_object()

        self.assertNotIn("api_token", data)
        self.assertNotIn("test-token", str(data))

    def test_blank_update_keeps_existing_token(self):
        controller = OpenInformController.objects.create(
            name="Controller",
            base_url="https://controller.example",
            api_token="test-token",
        )
        serializer = OpenInformControllerSerializer(context={"request": None})

        updated = serializer.update(controller, {"name": "Renamed", "api_token": ""})

        self.assertEqual("Renamed", updated.name)
        self.assertEqual("test-token", updated.api_token)
