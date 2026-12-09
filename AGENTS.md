# Working in OpenInform NetBox Plugin

This repository contains the Python/Django plugin for NetBox 4.7 and later.
It configures an OpenInform controller connection, displays read-only inventory
snapshots, supports manual synchronization, and links to existing NetBox
devices.

The controller's C# `OpenInform.NetBox` integration remains the automatic
NetBox writer. Do not turn this plugin into an autonomous writer or duplicate
the inform protocol, device provisioning, or firmware lifecycle here.

## Read the existing contracts

- `README.md` describes installation, the plugin API, and administrator flow.
- `docs/development.md` describes isolated and NetBox-hosted tests.
- `docs/agent-api.md` describes the plugin's authenticated agent-facing API.
- `src/openinform_netbox/client.py` defines the controller API client.
- `src/openinform_netbox/snapshot_store.py` defines read-only snapshot
  persistence.

Device onboarding and firmware work belong in the `open-inform/openinform`
repository. Start with its `docs/device-onboarding-cookbook.md` and
`docs/device-support.md`. This plugin consumes controller results; it does not
capture or provision physical devices.

## Set up an isolated environment

Use Python 3.12 or later. Follow `docs/development.md` to create `.venv` and
install `.[dev]` with an isolated `openinform` distribution. Do not make the
build depend on a sibling checkout, machine-specific path, or private capture.

Run the isolated checks from the repository root:

```sh
.venv/bin/python -m unittest discover -s tests -t . -v
.venv/bin/ruff format --check .
.venv/bin/ruff check .
.venv/bin/python -m pip check
.venv/bin/python -m build
```

Run `tox -e netbox` only in a disposable NetBox 4.7+ installation with
PostgreSQL and Redis. Never run NetBox-hosted tests against a production
database or a shared customer installation.

## Preserve security and data boundaries

Controller API keys and plugin API tokens are secrets. Never print them, place
them in fixtures, include them in logs, or commit them. Use masked
configuration fields and the existing authentication decorators. Preserve the
rules for configuration changes, downloads, and agent API access.

Inventory snapshots may contain private device and network identifiers. Use
synthetic examples in tests and documentation. Do not copy live database
exports, credentials, packet captures, or customer inventories into this
repository.

Keep manual synchronization explicit and reviewable. Do not add background
writes, hidden retries, or device mutations that are not part of the existing
contract. If a new controller interface is needed, document its contract and
implement the owning controller side in `open-inform/openinform` separately.

## Public artifacts and git

Keep documentation consistent with the built wheel and supported NetBox
versions. Test links from the files available in a fresh clone. The plugin is
independent and licensed `AGPL-3.0-only`; Ubiquiti and UniFi are Ubiquiti Inc.
trademarks.

Follow the configured git policy. Do not push, publish a release, or upload to
PyPI without an explicit request.
