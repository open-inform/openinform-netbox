from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

_MAC_PATTERN = re.compile(r"^[0-9a-f]{12}$")


@dataclass(frozen=True, slots=True)
class ControllerDeviceRecord:
    controller_device_id: int
    mac: str
    name: str
    model: str
    model_display: str
    firmware_version: str
    ip_address: str | None
    state: str
    adopted_at: datetime | None
    last_inform_at: datetime | None

    @property
    def openinform_id(self) -> str:
        return f"device:{self.mac}"


def normalize_mac(value: str) -> str:
    compact = value.strip().replace(":", "").replace("-", "").replace(".", "").lower()
    if not _MAC_PATTERN.fullmatch(compact):
        raise ValueError("invalid MAC address")
    return compact


def parse_device_list(payload: Any) -> list[ControllerDeviceRecord]:
    if not isinstance(payload, list):
        raise ValueError("expected a JSON array")

    devices = []
    seen_macs = set()
    for index, item in enumerate(payload):
        try:
            device = _parse_device(item)
        except ValueError as exc:
            raise ValueError(f"invalid device at index {index}: {exc}") from exc
        if device.mac in seen_macs:
            raise ValueError(f"duplicate MAC address at index {index}")
        seen_macs.add(device.mac)
        devices.append(device)
    return devices


def _parse_device(payload: Any) -> ControllerDeviceRecord:
    if not isinstance(payload, dict):
        raise ValueError("expected an object")

    device_id = payload.get("id")
    if isinstance(device_id, bool) or not isinstance(device_id, int) or device_id < 1:
        raise ValueError("id must be a positive integer")
    mac_value = payload.get("mac")
    if not isinstance(mac_value, str):
        raise ValueError("mac must be a string")
    state = payload.get("state")
    if not isinstance(state, str) or not state or len(state) > 50:
        raise ValueError("state must be a non-empty string of at most 50 characters")

    ip_address = _optional_text(payload, "ipAddress", 100)
    if ip_address:
        try:
            ip_address = str(ipaddress.ip_address(ip_address))
        except ValueError as exc:
            raise ValueError("ipAddress is invalid") from exc

    return ControllerDeviceRecord(
        controller_device_id=device_id,
        mac=normalize_mac(mac_value),
        name=_optional_text(payload, "name", 128),
        model=_optional_text(payload, "model", 100),
        model_display=_optional_text(payload, "modelDisplay", 200),
        firmware_version=_optional_text(payload, "firmwareVersion", 200),
        ip_address=ip_address or None,
        state=state,
        adopted_at=_optional_datetime(payload, "adoptedAt"),
        last_inform_at=_optional_datetime(payload, "lastInformAt"),
    )


def _optional_text(payload: dict[str, Any], key: str, max_length: int) -> str:
    value = payload.get(key)
    if value is None:
        return ""
    if not isinstance(value, str) or len(value) > max_length:
        raise ValueError(f"{key} must be a string of at most {max_length} characters")
    return value


def _optional_datetime(payload: dict[str, Any], key: str) -> datetime | None:
    value = payload.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{key} must be an ISO 8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{key} must be an ISO 8601 string") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed
