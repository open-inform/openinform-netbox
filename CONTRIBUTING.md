# Contributing to OpenInform NetBox Plugin

Follow [docs/development.md](docs/development.md) to create the virtual
environment, run isolated tests and lint, build distributions, and use a
disposable NetBox installation for hosted tests.

Use small, focused changes. Preserve the plugin's boundary: the C# controller
integration is the only automatic NetBox writer, while this plugin stores
controller configuration and read-only inventory snapshots. Never include
controller tokens, production data, private addresses, or customer identifiers
in tests or issue reports.

Update documentation and tests for behavior changes. Do not claim NetBox-hosted
coverage from isolated unit tests.

## Developer Certificate of Origin

Every commit must include a `Signed-off-by` trailer using the contributor's
real name and an email address they control:

```text
Signed-off-by: Jane Contributor <jane@example.net>
```

The sign-off certifies the terms in [DCO](DCO). Add it with `git commit -s`.
It is a certification of origin, not a copyright assignment. Contributions are
licensed under `AGPL-3.0-only`, matching [LICENSE](LICENSE).

Contributors must have the right to submit everything in their change.
AI-assisted contributions are subject to the same review, testing, DCO, and
license requirements as other contributions. Do not submit generated material
that you have not reviewed or cannot license under these terms.

Participation follows the [Code of Conduct](CODE_OF_CONDUCT.md). Project roles
and decision-making are described in [GOVERNANCE.md](GOVERNANCE.md).
