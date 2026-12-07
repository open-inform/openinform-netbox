# OpenInform NetBox Plugin

OpenInform NetBox Plugin displays read-only OpenInform controller inventory inside NetBox. It supports multiple controllers, manual synchronization, controller database health, device details, and links to existing NetBox devices.

This is a Python/Django NetBox plugin. It is separate from the C# `OpenInform.NetBox` integration that automatically writes NetBox objects. The plugin does not implement the device protocol, provisioning, adoption, or a second automatic NetBox writer.

## Features

- Configure any number of OpenInform controllers, each with its own URL, bearer token, TLS setting, and request timeout.
- Synchronize `GET /healthz/db` and `GET /api/devices/` on demand.
- Keep a local, read-only snapshot of the latest successful inventory response.
- Link snapshots to existing NetBox devices through the established `openinform_id` custom field.
- Browse controllers and devices in the NetBox UI and REST API.
- Preserve the previous snapshot when a controller request fails.

## Requirements

- NetBox 4.7.0 or later.
- Python 3.12 or later, as supported by the NetBox installation.
- An OpenInform controller reachable from NetBox. The plugin sends `Authorization: Bearer <token>` and expects the controller's admin API key authentication. The controller API contract is documented in [docs/controller-api.md](docs/controller-api.md).

NetBox supplies Django and the NetBox plugin framework. The only additional runtime dependency is `requests`, declared in `pyproject.toml`.

## Installation

Install the package into the same Python virtual environment as NetBox. For a source checkout, run this with the NetBox environment's Python:

```sh
python -m pip install /path/to/openinform-netbox
```

Add the plugin to `configuration.py`:

```python
PLUGINS = [
    "openinform_netbox",
]
```

Apply its database migrations from the NetBox directory:

```sh
python manage.py migrate openinform_netbox
```

Restart NetBox and its workers using the process manager for the installation. No plugin-specific worker or scheduled task is required.

For upgrades, install the new package version and run the same migration command. See [COMPATIBILITY.md](COMPATIBILITY.md) before upgrading NetBox.

## Configure a controller

1. Open **Plugins > OpenInform controllers** in NetBox.
2. Add a controller name and its base URL, such as `https://controller.example`. A reverse-proxy path prefix is supported.
3. Enter the OpenInform API token. Leave TLS verification enabled unless a disposable test controller uses a self-signed certificate.
4. Save the controller, open its detail page, and select **Synchronize now**.

Users need the plugin's view permissions to see inventory and its change permission for `OpenInform controller` to run synchronization. Controller add, change, and delete permissions follow NetBox's normal object permission model.

The token is stored unencrypted in the NetBox database so synchronization can authenticate. Anyone able to read the database or its backups can recover it. The token is never included in HTML, REST responses, or application error messages. Protect database access and backups accordingly, restrict controller configuration permissions, and use a dedicated token with the least privilege the controller supports. Leaving the token field blank during an edit keeps the existing token.

## Inventory mapping

The plugin uses the controller integration's `openinform_id` custom field. In NetBox API filters this is commonly written as `cf_openinform_id`.

For a controller device with normalized MAC address `0200000a0b0c`, the expected custom field value is:

```text
device:0200000a0b0c
```

A snapshot links to a NetBox device only when exactly one device has that value. Multiple matches are reported as ambiguous and remain unlinked. An unmatched snapshot remains visible so an operator can correct the custom field and synchronize again.

Synchronization changes only the plugin's own controller and snapshot records. It never creates, updates, or deletes NetBox sites, devices, custom fields, tags, interfaces, or other foreign objects. Deleting a controller deletes its plugin-owned snapshots; it does not delete linked NetBox devices.

## REST API

The NetBox API root is `/api/plugins/openinform/`:

- `GET /controllers/` lists controllers. Controller create and update operations accept `api_token` as a write-only field.
- `PATCH /controllers/{id}/sync/` runs manual synchronization. PATCH makes NetBox enforce the controller's change permission.
- `GET /devices/` lists inventory snapshots. This resource is read-only.

Normal NetBox authentication and object permissions apply. A remote controller failure from the sync action returns HTTP 502; a disabled controller returns HTTP 400.

## Scope and limitations

- Synchronization is manual. There is no scheduler in version 0.1.0.
- Inventory is refreshed from the controller's current device summary, not from raw inform packets.
- The plugin does not expose device provisioning or mutation actions.
- TLS verification, HTTP timeouts, response shape checks, and duplicate MAC checks are enabled by default. Disabling TLS verification is intended only for testing.
- A controller token cannot authorize a finer-grained read-only operation unless OpenInform itself provides that permission. The plugin nevertheless makes only GET requests during synchronization.

Development and NetBox-hosted test instructions are in [docs/development.md](docs/development.md).

Project policies are in [CONTRIBUTING.md](CONTRIBUTING.md),
[GOVERNANCE.md](GOVERNANCE.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and
[SECURITY.md](SECURITY.md).

## License and trademarks

Copyright (C) 2026 SipMX LLC.

OpenInform NetBox Plugin is licensed under the GNU Affero General Public License v3.0 only. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

Ubiquiti and UniFi are Ubiquiti Inc. trademarks. This independent project is not affiliated with, endorsed by, or sponsored by Ubiquiti.
