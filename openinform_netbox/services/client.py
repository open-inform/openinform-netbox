from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit, urlunsplit

import requests

from .inventory import ControllerDeviceRecord, parse_device_list


class OpenInformError(Exception):
    """A controller error that is safe to show to an operator."""


class OpenInformConnectionError(OpenInformError):
    pass


class OpenInformResponseError(OpenInformError):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def normalize_base_url(value: str) -> str:
    value = value.strip().rstrip("/")
    parts = urlsplit(value)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("Enter an absolute http:// or https:// URL.")
    if parts.username or parts.password:
        raise ValueError("Do not include credentials in the controller URL.")
    if parts.query or parts.fragment:
        raise ValueError("The controller URL cannot include a query string or fragment.")
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


class OpenInformClient:
    def __init__(
        self,
        base_url: str,
        api_token: str,
        timeout: int = 10,
        verify_tls: bool = True,
        session: requests.Session | None = None,
    ):
        self.base_url = normalize_base_url(base_url)
        self._api_token = api_token
        self.timeout = timeout
        self.verify_tls = verify_tls
        self.session = session or requests.Session()

    def get_devices(self) -> list[ControllerDeviceRecord]:
        try:
            return parse_device_list(self._get_json("/api/devices/"))
        except ValueError as exc:
            raise OpenInformResponseError(
                f"OpenInform returned invalid device inventory: {exc}"
            ) from exc

    def get_health(self) -> dict[str, Any]:
        payload = self._get_json("/healthz/db")
        if not isinstance(payload, dict) or not isinstance(payload.get("canConnect"), bool):
            raise OpenInformResponseError("The controller returned an invalid health response.")
        provider = payload.get("provider")
        if provider is not None and (not isinstance(provider, str) or len(provider) > 100):
            raise OpenInformResponseError("The controller returned an invalid database provider.")
        if not payload["canConnect"]:
            raise OpenInformResponseError("The controller database health check failed.")
        return payload

    def _get_json(self, path: str) -> Any:
        headers = {"Accept": "application/json"}
        if self._api_token:
            headers["Authorization"] = f"Bearer {self._api_token}"
        url = f"{self.base_url}{path}"
        try:
            response = self.session.get(
                url,
                headers=headers,
                timeout=self.timeout,
                verify=self.verify_tls,
            )
        except requests.RequestException as exc:
            raise OpenInformConnectionError(
                self._redact(f"Could not connect to OpenInform: {exc}")
            ) from exc

        if response.status_code in (401, 403):
            raise OpenInformResponseError(
                "OpenInform rejected the API token.", response.status_code
            )
        if response.status_code >= 400:
            detail = self._response_detail(response)
            message = f"OpenInform returned HTTP {response.status_code}."
            if detail:
                message = f"{message} {detail}"
            raise OpenInformResponseError(self._redact(message), response.status_code)
        try:
            return response.json()
        except ValueError as exc:
            raise OpenInformResponseError("OpenInform returned invalid JSON.") from exc

    @staticmethod
    def _response_detail(response: requests.Response) -> str:
        try:
            payload = response.json()
        except ValueError:
            return ""
        if isinstance(payload, dict):
            for key in ("detail", "error", "title"):
                if isinstance(payload.get(key), str):
                    return payload[key][:300]
        return ""

    def _redact(self, message: str) -> str:
        if self._api_token:
            message = message.replace(self._api_token, "[redacted]")
        return message
