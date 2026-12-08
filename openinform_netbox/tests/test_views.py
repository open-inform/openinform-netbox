from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from openinform_netbox.models import ControllerDevice, OpenInformController


class ReadOnlyInventoryViewTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="test-password",
        )
        self.client.force_login(user)
        self.controller = OpenInformController.objects.create(
            name="Controller",
            base_url="https://controller.example",
            api_token="test-token",
        )
        self.device = ControllerDevice.objects.create(
            controller=self.controller,
            controller_device_id=7,
            mac="0200000a0b0c",
            name="Access switch",
            model="USW24",
            model_display="Example Switch 24",
            state="Adopted",
            last_seen_at=timezone.now(),
        )

    def test_controller_detail_renders_inventory_snapshot(self):
        response = self.client.get(self.controller.get_absolute_url())

        self.assertEqual(200, response.status_code)
        self.assertContains(response, "Inventory snapshot")
        self.assertContains(response, self.device.display_name)
        self.assertContains(response, self.device.get_absolute_url())
        self.assertNotContains(response, "controllerdevice_edit")
        self.assertNotContains(response, "controllerdevice_delete")

    def test_device_list_renders_read_only_inventory(self):
        response = self.client.get(reverse("plugins:openinform_netbox:controllerdevice_list"))

        self.assertEqual(200, response.status_code)
        self.assertContains(response, self.device.display_name)
        self.assertContains(response, self.device.get_absolute_url())
        self.assertNotContains(response, "controllerdevice_edit")
        self.assertNotContains(response, "controllerdevice_delete")
