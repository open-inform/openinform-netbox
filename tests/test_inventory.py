import unittest
from datetime import UTC

from openinform_netbox.services.inventory import normalize_mac, parse_device_list


class InventoryTests(unittest.TestCase):
    def test_parse_device_list(self):
        devices = parse_device_list(
            [
                {
                    "id": 7,
                    "mac": "02:00:00:0A:0B:0C",
                    "name": "Access switch",
                    "model": "USW24",
                    "modelDisplay": "Example Switch 24",
                    "firmwareVersion": "1.2.3",
                    "ipAddress": "192.0.2.10",
                    "state": "Adopted",
                    "adoptedAt": "2026-01-02T03:04:05Z",
                    "lastInformAt": "2026-01-02T03:05:06",
                }
            ]
        )

        self.assertEqual(1, len(devices))
        device = devices[0]
        self.assertEqual(7, device.controller_device_id)
        self.assertEqual("0200000a0b0c", device.mac)
        self.assertEqual("device:0200000a0b0c", device.openinform_id)
        self.assertEqual("192.0.2.10", device.ip_address)
        self.assertEqual(UTC, device.adopted_at.tzinfo)
        self.assertEqual(UTC, device.last_inform_at.tzinfo)

    def test_empty_list_is_valid(self):
        self.assertEqual([], parse_device_list([]))

    def test_rejects_non_list(self):
        with self.assertRaisesRegex(ValueError, "expected a JSON array"):
            parse_device_list({"results": []})

    def test_rejects_duplicate_mac(self):
        item = {"id": 1, "mac": "0200000a0b0c", "state": "Adopted"}
        duplicate = {"id": 2, "mac": "02:00:00:0A:0B:0C", "state": "Adopted"}
        with self.assertRaisesRegex(ValueError, "duplicate MAC"):
            parse_device_list([item, duplicate])

    def test_rejects_invalid_ip(self):
        with self.assertRaisesRegex(ValueError, "ipAddress is invalid"):
            parse_device_list(
                [
                    {
                        "id": 1,
                        "mac": "0200000a0b0c",
                        "state": "Adopted",
                        "ipAddress": "not-an-ip",
                    }
                ]
            )

    def test_rejects_boolean_id(self):
        with self.assertRaisesRegex(ValueError, "id must be a positive integer"):
            parse_device_list([{"id": True, "mac": "0200000a0b0c", "state": "Adopted"}])

    def test_rejects_unknown_timestamp(self):
        with self.assertRaisesRegex(ValueError, "lastInformAt must be an ISO 8601 string"):
            parse_device_list(
                [
                    {
                        "id": 1,
                        "mac": "0200000a0b0c",
                        "state": "Adopted",
                        "lastInformAt": "yesterday",
                    }
                ]
            )

    def test_normalize_mac_rejects_invalid_length(self):
        with self.assertRaisesRegex(ValueError, "invalid MAC address"):
            normalize_mac("02:00:00")


if __name__ == "__main__":
    unittest.main()
