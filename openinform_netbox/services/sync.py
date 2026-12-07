from __future__ import annotations

from dataclasses import dataclass

from dcim.models import Device as NetBoxDevice
from django.db import transaction
from django.utils import timezone

from openinform_netbox.choices import SyncStatusChoices
from openinform_netbox.models import ControllerDevice, OpenInformController

from .client import OpenInformClient, OpenInformError


class SynchronizationError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class SyncResult:
    device_count: int
    linked_count: int
    ambiguous_count: int


def sync_controller(controller: OpenInformController) -> SyncResult:
    if not controller.enabled:
        raise SynchronizationError("This controller is disabled.")

    controller.last_sync_status = SyncStatusChoices.RUNNING
    controller.last_sync_error = ""
    controller.save(update_fields=("last_sync_status", "last_sync_error", "last_updated"))

    client = OpenInformClient(
        base_url=controller.base_url,
        api_token=controller.api_token,
        timeout=controller.request_timeout,
        verify_tls=controller.verify_tls,
    )
    try:
        health = client.get_health()
        records = client.get_devices()
    except OpenInformError as exc:
        controller.last_sync_at = timezone.now()
        controller.last_sync_status = SyncStatusChoices.FAILED
        controller.last_sync_error = str(exc)[:2000]
        controller.last_database_connected = None
        controller.last_database_provider = ""
        controller.save(
            update_fields=(
                "last_sync_at",
                "last_sync_status",
                "last_sync_error",
                "last_database_connected",
                "last_database_provider",
                "last_updated",
            )
        )
        raise

    matches = _netbox_device_matches(records)
    synced_at = timezone.now()
    linked_count = 0
    ambiguous_count = 0
    with transaction.atomic():
        for record in records:
            candidates = matches.get(record.openinform_id, ())
            netbox_device = candidates[0] if len(candidates) == 1 else None
            match_error = ""
            if len(candidates) > 1:
                ambiguous_count += 1
                match_error = f"Multiple NetBox devices use {record.openinform_id}."
            elif netbox_device:
                linked_count += 1

            ControllerDevice.objects.update_or_create(
                controller=controller,
                mac=record.mac,
                defaults={
                    "controller_device_id": record.controller_device_id,
                    "name": record.name,
                    "model": record.model,
                    "model_display": record.model_display,
                    "firmware_version": record.firmware_version,
                    "ip_address": record.ip_address,
                    "state": record.state,
                    "adopted_at": record.adopted_at,
                    "last_inform_at": record.last_inform_at,
                    "last_seen_at": synced_at,
                    "netbox_device": netbox_device,
                    "match_error": match_error,
                },
            )
        ControllerDevice.objects.filter(controller=controller).exclude(
            mac__in=[record.mac for record in records]
        ).delete()

        controller.last_sync_at = synced_at
        controller.last_sync_status = SyncStatusChoices.SUCCESS
        controller.last_sync_error = ""
        controller.last_device_count = len(records)
        controller.last_database_connected = health["canConnect"]
        controller.last_database_provider = health.get("provider") or ""
        controller.save(
            update_fields=(
                "last_sync_at",
                "last_sync_status",
                "last_sync_error",
                "last_device_count",
                "last_database_connected",
                "last_database_provider",
                "last_updated",
            )
        )

    return SyncResult(len(records), linked_count, ambiguous_count)


def _netbox_device_matches(records):
    matches = {}
    keys = {record.openinform_id for record in records}
    devices = NetBoxDevice.objects.filter(custom_field_data__openinform_id__in=keys)
    for device in devices:
        key = device.custom_field_data.get("openinform_id")
        if key in keys:
            matches.setdefault(key, []).append(device)
    return matches
