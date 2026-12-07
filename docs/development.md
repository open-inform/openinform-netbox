# Development

## Repository layout

- `openinform_netbox/models.py`: controller configuration and plugin-owned inventory snapshots.
- `openinform_netbox/services/client.py`: bearer-authenticated HTTP, timeouts, TLS settings, and safe errors.
- `openinform_netbox/services/inventory.py`: controller JSON validation and normalization without Django dependencies.
- `openinform_netbox/services/sync.py`: transactional snapshot replacement and read-only NetBox device matching.
- `openinform_netbox/views.py` and `templates/`: NetBox management UI.
- `openinform_netbox/api/`: NetBox REST serializers, viewsets, and routes.
- `tests/`: isolated unit tests that do not need NetBox or Django.
- `openinform_netbox/tests/`: tests hosted by a real NetBox installation and its test database.

The C# `OpenInform.NetBox` integration owns automatic writes to NetBox. Do not add automatic object reconciliation to this plugin. The plugin's only foreign-object association is the nullable `ControllerDevice.netbox_device` reference, resolved from the existing `openinform_id` custom field.

## Isolated unit tests

Create a virtual environment in the repository and install the declared runtime and development dependencies:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
```

Run the unit tests, lint checks, and package build:

```sh
.venv/bin/python -m unittest discover -s tests -t . -v
.venv/bin/ruff check .
.venv/bin/python -m build
```

The isolated tests stub only `PluginConfig` when NetBox is absent. HTTP calls use mocked sessions. They do not contact a controller, NetBox, or a live host.

The GitHub Actions workflow runs these checks on Ubuntu with Python 3.12, including Ruff formatting, dependency consistency, and both distribution builds. NetBox-hosted tests remain a separate disposable-environment check.

Both distributions include `LICENSE`, `NOTICE`, and `THIRD_PARTY_NOTICES.md`. The notices distinguish the plugin's declared runtime dependencies from code actually bundled in the wheel and source distribution; update them when the dependency graph changes.

## NetBox-hosted tests

Use a disposable NetBox 4.7 or later development installation. Do not run these tests against a production database. Django creates a separate test database, but the test run still needs permission to create and destroy it in the configured PostgreSQL server.

Install the plugin into NetBox's environment, add `openinform_netbox` to `PLUGINS`, and run from the NetBox directory:

```sh
python manage.py test openinform_netbox
```

The hosted tests cover successful sync, custom field mapping, ambiguous mappings, stale snapshot deletion, failed-sync retention, disabled controllers, and token serialization. The OpenInform HTTP client is mocked so these tests need no running controller.

To check migration generation while developing, set `DEVELOPER=True` in the disposable installation's `configuration.py`, then run:

```sh
python manage.py makemigrations openinform_netbox --check --dry-run
```

The command should report no changes. If the model changes intentionally, regenerate and review a new migration rather than editing a migration that has already been released.

## Manual acceptance checklist

1. Run `python manage.py migrate openinform_netbox` and confirm both plugin models appear in NetBox.
2. Add a controller through **Plugins > OpenInform controllers**. Confirm the token field is not populated when the edit page is reopened.
3. Inspect `GET /api/plugins/openinform/controllers/` and confirm no `api_token` field or token value appears.
4. Synchronize a disposable controller and verify its database health, inventory count, device details, and last sync time.
5. Set `openinform_id` to `device:<mac>` on one existing NetBox device and synchronize again. Confirm the snapshot links to it and the NetBox device remains unchanged.
6. Assign the same value to a second device and confirm the next sync reports an ambiguous match without changing either device.
7. Stop the disposable controller and synchronize. Confirm the error is visible, the previous snapshot remains, and no token appears in the message.
8. Test an invalid token, an unreachable URL, a self-signed test certificate, and a slow response. Confirm each fails within the configured timeout and does not replace inventory.
9. Confirm a user without the controller change permission cannot run the UI or REST sync action.

## Supported NetBox interfaces

The implementation targets the documented NetBox plugin API: `PluginConfig`, `NetBoxModel`, `NetBoxModelForm`, `NetBoxTable`, generic model views, `register_model_view`, `get_model_urls`, `PluginMenuItem`, `NetBoxModelSerializer`, `NetBoxModelViewSet`, and `NetBoxRouter`.

Official references:

- [Plugin development](https://netboxlabs.com/docs/netbox/plugins/development/)
- [Models](https://netboxlabs.com/docs/netbox/plugins/development/models/)
- [Forms](https://netboxlabs.com/docs/netbox/plugins/development/forms/)
- [Views](https://netboxlabs.com/docs/netbox/plugins/development/views/)
- [Tables](https://netboxlabs.com/docs/netbox/plugins/development/tables/)
- [REST API](https://netboxlabs.com/docs/netbox/plugins/development/rest-api/)
- [Navigation](https://netboxlabs.com/docs/netbox/plugins/development/navigation/)
