# Security policy

## Supported versions

Security fixes are applied to the latest release on the `main` branch. Older
releases do not receive routine backports while the plugin is in its initial
0.x development series.

## Report a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/open-inform/openinform-netbox/security/advisories/new).
Do not open a public issue for a vulnerability, credential exposure, or
exploitable authentication problem.

Include the affected version, NetBox version, deployment context, reproduction
steps, impact, and any suggested mitigation. Remove tokens, passwords, private
addresses, customer data, and raw captures from the report unless a maintainer
provides a secure transfer method.

The maintainers will acknowledge reports as promptly as their availability
permits, assess the issue, coordinate a fix, and credit reporters when desired.
No fixed response-time or bug-bounty commitment is made.

## Security-sensitive behavior

Controller API tokens are stored unencrypted in the NetBox database. Anyone
able to read the database or its backups can recover them, so protect both and
use a dedicated controller token. Tokens must never appear in HTML, REST
responses, logs, exceptions, or issue reports. TLS verification is enabled by
default. The plugin makes read-only controller requests during synchronization
and does not create or modify NetBox devices.

Run NetBox-hosted tests only in a disposable installation. Never point them at
a production database or use production controller credentials for testing.
