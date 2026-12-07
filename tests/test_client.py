import unittest
from unittest.mock import Mock

import requests

from openinform_netbox.services.client import (
    OpenInformClient,
    OpenInformConnectionError,
    OpenInformResponseError,
    normalize_base_url,
)


class StubResponse:
    def __init__(self, payload=None, status_code=200, json_error=False):
        self.payload = payload
        self.status_code = status_code
        self.json_error = json_error

    def json(self):
        if self.json_error:
            raise ValueError("invalid JSON")
        return self.payload


class ClientTests(unittest.TestCase):
    def make_client(self, response=None, token="test-token"):
        session = Mock()
        session.get.return_value = response or StubResponse([])
        return OpenInformClient(
            base_url="https://controller.example/root/",
            api_token=token,
            timeout=17,
            verify_tls=False,
            session=session,
        )

    def test_sends_bearer_token_timeout_and_tls_setting(self):
        client = self.make_client()
        self.assertEqual([], client.get_devices())

        client.session.get.assert_called_once_with(
            "https://controller.example/root/api/devices/",
            headers={
                "Accept": "application/json",
                "Authorization": "Bearer test-token",
            },
            timeout=17,
            verify=False,
        )

    def test_health_response(self):
        client = self.make_client(
            StubResponse(
                {
                    "provider": "SQLite",
                    "canConnect": True,
                }
            )
        )
        self.assertEqual("SQLite", client.get_health()["provider"])

    def test_failed_database_health_is_an_error(self):
        client = self.make_client(StubResponse({"canConnect": False}))
        with self.assertRaisesRegex(OpenInformResponseError, "health check failed"):
            client.get_health()

    def test_authentication_error_is_explicit(self):
        client = self.make_client(StubResponse({}, status_code=401))
        with self.assertRaisesRegex(OpenInformResponseError, "rejected the API token"):
            client.get_devices()

    def test_error_detail_cannot_leak_token(self):
        client = self.make_client(
            StubResponse(
                {"error": "Rejected test-token"},
                status_code=500,
            )
        )
        with self.assertRaises(OpenInformResponseError) as caught:
            client.get_devices()
        self.assertNotIn("test-token", str(caught.exception))
        self.assertIn("[redacted]", str(caught.exception))
        self.assertEqual(500, caught.exception.status_code)

    def test_connection_error_cannot_leak_token(self):
        client = self.make_client()
        client.session.get.side_effect = requests.ConnectionError("failed test-token")
        with self.assertRaises(OpenInformConnectionError) as caught:
            client.get_devices()
        self.assertNotIn("test-token", str(caught.exception))

    def test_invalid_json(self):
        client = self.make_client(StubResponse(json_error=True))
        with self.assertRaisesRegex(OpenInformResponseError, "invalid JSON"):
            client.get_devices()

    def test_invalid_inventory_shape(self):
        client = self.make_client(StubResponse({"results": []}))
        with self.assertRaisesRegex(OpenInformResponseError, "invalid device inventory"):
            client.get_devices()

    def test_normalizes_base_url(self):
        self.assertEqual(
            "https://controller.example/root",
            normalize_base_url(" https://controller.example/root/ "),
        )

    def test_rejects_credentials_in_base_url(self):
        with self.assertRaisesRegex(ValueError, "Do not include credentials"):
            normalize_base_url("https://user:password@controller.example")

    def test_rejects_query_in_base_url(self):
        with self.assertRaisesRegex(ValueError, "cannot include a query"):
            normalize_base_url("https://controller.example?token=value")

    def test_rejects_non_http_url(self):
        with self.assertRaisesRegex(ValueError, "absolute http"):
            normalize_base_url("file:///tmp/controller")


if __name__ == "__main__":
    unittest.main()
