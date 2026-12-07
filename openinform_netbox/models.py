from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from netbox.models import NetBoxModel

from .choices import SyncStatusChoices
from .services.client import normalize_base_url


class OpenInformController(NetBoxModel):
    name = models.CharField(max_length=100, unique=True)
    base_url = models.CharField(max_length=500, unique=True)
    api_token = models.TextField(blank=True)
    verify_tls = models.BooleanField(default=True)
    request_timeout = models.PositiveSmallIntegerField(
        default=10,
        validators=(MinValueValidator(1), MaxValueValidator(120)),
        help_text="Connection and read timeout in seconds (1-120).",
    )
    enabled = models.BooleanField(default=True)
    last_sync_at = models.DateTimeField(blank=True, null=True)
    last_sync_status = models.CharField(
        max_length=20,
        choices=SyncStatusChoices,
        default=SyncStatusChoices.NEVER,
    )
    last_sync_error = models.TextField(blank=True)
    last_device_count = models.PositiveIntegerField(default=0)
    last_database_connected = models.BooleanField(blank=True, null=True)
    last_database_provider = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "OpenInform controller"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("plugins:openinform_netbox:openinformcontroller", args=(self.pk,))

    def get_last_sync_status_color(self):
        return SyncStatusChoices.colors.get(self.last_sync_status)

    def serialize_object(self, exclude=None):
        excluded = set(exclude or ()) | {"api_token"}
        return super().serialize_object(exclude=excluded)

    def clean(self):
        super().clean()
        try:
            self.base_url = normalize_base_url(self.base_url)
        except ValueError as exc:
            raise ValidationError({"base_url": str(exc)}) from exc


class ControllerDevice(NetBoxModel):
    controller = models.ForeignKey(
        to="openinform_netbox.OpenInformController",
        on_delete=models.CASCADE,
        related_name="devices",
    )
    controller_device_id = models.PositiveBigIntegerField()
    mac = models.CharField(max_length=12)
    name = models.CharField(max_length=128, blank=True)
    model = models.CharField(max_length=100, blank=True)
    model_display = models.CharField(max_length=200, blank=True)
    firmware_version = models.CharField(max_length=200, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    state = models.CharField(max_length=50)
    adopted_at = models.DateTimeField(blank=True, null=True)
    last_inform_at = models.DateTimeField(blank=True, null=True)
    last_seen_at = models.DateTimeField()
    netbox_device = models.ForeignKey(
        to="dcim.Device",
        on_delete=models.SET_NULL,
        related_name="openinform_snapshots",
        blank=True,
        null=True,
    )
    match_error = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ("controller", "mac")
        verbose_name = "OpenInform device"
        constraints = (
            models.UniqueConstraint(
                fields=("controller", "mac"),
                name="openinform_netbox_unique_controller_mac",
            ),
        )

    def __str__(self):
        return self.display_name

    @property
    def display_name(self):
        return self.name or self.model_display or self.model or self.formatted_mac

    @property
    def formatted_mac(self):
        return ":".join(self.mac[index : index + 2] for index in range(0, 12, 2))

    @property
    def openinform_id(self):
        return f"device:{self.mac}"

    def get_absolute_url(self):
        return reverse("plugins:openinform_netbox:controllerdevice", args=(self.pk,))
