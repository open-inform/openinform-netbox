from unittest.mock import patch

from dcim.models import Device, DeviceRole, DeviceType, Manufacturer, Site
from django.test import TestCase

from openinform_netbox.choices import SyncStatusChoices
from openinform_netbox.models import ControllerDevice, OpenInformController
from openinform_netbox.services.client import OpenInformResponseError
from openinform_netbox.services.inventory import ControllerDeviceRecord
from openinform_netbox.services.sync import SynchronizationError, sync_controller

MAC = "0200000a0b0c"


def device_record(mac=MAC):
    return ControllerDeviceRecord(
        controller_device_id=7,
        mac=mac,
        name="Access switch",
        model="USW24",
        model_display="Example Switch 24",
        firmware_version="1.2.3",
        ip_address="192.0.2.10",
        state="Adopted",
        adopted_at=None,
        last_inform_at=None,
    )


@patch("openinform_netbox.services.sync.OpenInformClient")
class SyncServiceTests(TestCase):
    def setUp(self):
        self.controller = OpenInformController.objects.create(
            name="Controller",
            base_url="https://controller.example",
            api_token="test-token",
        )

    def configure_client(self, client_class, records=None):
        client = client_class.return_value
        client.get_health.return_value = {
            "provider": "SQLite",
            "canConnect": True,
        }
        client.get_devices.return_value = records if records is not None else [device_record()]
        return client

    def test_sync_replaces_only_plugin_snapshots(self, client_class):
        self.configure_client(client_class)

        result = sync_controller(self.controller)

        self.controller.refresh_from_db()
        self.assertEqual(1, result.device_count)
        self.assertEqual(0, result.linked_count)
        self.assertEqual(SyncStatusChoices.SUCCESS, self.controller.last_sync_status)
        self.assertEqual(1, self.controller.last_device_count)
        self.assertTrue(self.controller.last_database_connected)
        snapshot = ControllerDevice.objects.get()
        self.assertEqual(MAC, snapshot.mac)
        self.assertIsNone(snapshot.netbox_device)
        self.assertEqual(0, Device.objects.count())

    def test_sync_links_existing_custom_field_without_changing_device(self, client_class):
        self.configure_client(client_class)
        netbox_device = self.make_netbox_device("Switch 1")
        original_name = netbox_device.name

        result = sync_controller(self.controller)

        netbox_device.refresh_from_db()
        snapshot = ControllerDevice.objects.get()
        self.assertEqual(netbox_device, snapshot.netbox_device)
        self.assertEqual(original_name, netbox_device.name)
        self.assertEqual(1, result.linked_count)

    def test_ambiguous_custom_field_is_not_linked(self, client_class):
        self.configure_client(client_class)
        self.make_netbox_device("Switch 1")
        self.make_netbox_device("Switch 2")

        result = sync_controller(self.controller)

        snapshot = ControllerDevice.objects.get()
        self.assertIsNone(snapshot.netbox_device)
        self.assertIn("Multiple NetBox devices", snapshot.match_error)
        self.assertEqual(1, result.ambiguous_count)

    def test_empty_inventory_deletes_snapshot_not_netbox_device(self, client_class):
        netbox_device = self.make_netbox_device("Switch 1")
        self.configure_client(client_class)
        sync_controller(self.controller)
        self.configure_client(client_class, records=[])

        sync_controller(self.controller)

        self.assertFalse(ControllerDevice.objects.exists())
        self.assertTrue(Device.objects.filter(pk=netbox_device.pk).exists())

    def test_failed_sync_keeps_previous_snapshot(self, client_class):
        self.configure_client(client_class)
        sync_controller(self.controller)
        client_class.return_value.get_health.side_effect = OpenInformResponseError("Unavailable")

        with self.assertRaises(OpenInformResponseError):
            sync_controller(self.controller)

        self.controller.refresh_from_db()
        self.assertEqual(SyncStatusChoices.FAILED, self.controller.last_sync_status)
        self.assertEqual("Unavailable", self.controller.last_sync_error)
        self.assertEqual(1, ControllerDevice.objects.count())

    def test_disabled_controller_does_not_call_api(self, client_class):
        self.controller.enabled = False
        self.controller.save()

        with self.assertRaises(SynchronizationError):
            sync_controller(self.controller)
        client_class.assert_not_called()

    @staticmethod
    def make_netbox_device(name):
        site, _ = Site.objects.get_or_create(name="Site 1", defaults={"slug": "site-1"})
        manufacturer, _ = Manufacturer.objects.get_or_create(
            name="Manufacturer 1",
            defaults={"slug": "manufacturer-1"},
        )
        device_type, _ = DeviceType.objects.get_or_create(
            manufacturer=manufacturer,
            model="Model 1",
            defaults={"slug": "model-1"},
        )
        role, _ = DeviceRole.objects.get_or_create(
            name="Role 1",
            defaults={"slug": "role-1"},
        )
        return Device.objects.create(
            name=name,
            site=site,
            device_type=device_type,
            role=role,
            custom_field_data={"openinform_id": f"device:{MAC}"},
        )
