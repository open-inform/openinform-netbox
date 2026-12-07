import django.core.validators
import django.db.models.deletion
import netbox.models.deletion
import taggit.managers
import utilities.json
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("dcim", "__latest__"),
        ("extras", "__latest__"),
    ]

    operations = [
        migrations.CreateModel(
            name="OpenInformController",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(
                        blank=True,
                        default=dict,
                        encoder=utilities.json.CustomFieldJSONEncoder,
                    ),
                ),
                ("name", models.CharField(max_length=100, unique=True)),
                ("base_url", models.CharField(max_length=500, unique=True)),
                ("api_token", models.TextField(blank=True)),
                ("verify_tls", models.BooleanField(default=True)),
                (
                    "request_timeout",
                    models.PositiveSmallIntegerField(
                        default=10,
                        help_text="Connection and read timeout in seconds (1-120).",
                        validators=[
                            django.core.validators.MinValueValidator(1),
                            django.core.validators.MaxValueValidator(120),
                        ],
                    ),
                ),
                ("enabled", models.BooleanField(default=True)),
                ("last_sync_at", models.DateTimeField(blank=True, null=True)),
                ("last_sync_status", models.CharField(default="never", max_length=20)),
                ("last_sync_error", models.TextField(blank=True)),
                ("last_device_count", models.PositiveIntegerField(default=0)),
                ("last_database_connected", models.BooleanField(blank=True, null=True)),
                ("last_database_provider", models.CharField(blank=True, max_length=100)),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={
                "verbose_name": "OpenInform controller",
                "ordering": ("name",),
            },
            bases=(netbox.models.deletion.DeleteMixin, models.Model),
        ),
        migrations.CreateModel(
            name="ControllerDevice",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(
                        blank=True,
                        default=dict,
                        encoder=utilities.json.CustomFieldJSONEncoder,
                    ),
                ),
                ("controller_device_id", models.PositiveBigIntegerField()),
                ("mac", models.CharField(max_length=12)),
                ("name", models.CharField(blank=True, max_length=128)),
                ("model", models.CharField(blank=True, max_length=100)),
                ("model_display", models.CharField(blank=True, max_length=200)),
                ("firmware_version", models.CharField(blank=True, max_length=200)),
                ("ip_address", models.GenericIPAddressField(blank=True, null=True)),
                ("state", models.CharField(max_length=50)),
                ("adopted_at", models.DateTimeField(blank=True, null=True)),
                ("last_inform_at", models.DateTimeField(blank=True, null=True)),
                ("last_seen_at", models.DateTimeField()),
                ("match_error", models.CharField(blank=True, max_length=300)),
                (
                    "controller",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="devices",
                        to="openinform_netbox.openinformcontroller",
                    ),
                ),
                (
                    "netbox_device",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="openinform_snapshots",
                        to="dcim.device",
                    ),
                ),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={
                "verbose_name": "OpenInform device",
                "ordering": ("controller", "mac"),
            },
            bases=(netbox.models.deletion.DeleteMixin, models.Model),
        ),
        migrations.AddConstraint(
            model_name="controllerdevice",
            constraint=models.UniqueConstraint(
                fields=("controller", "mac"),
                name="openinform_netbox_unique_controller_mac",
            ),
        ),
    ]
