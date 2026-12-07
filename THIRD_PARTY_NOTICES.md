# Third-party notices

OpenInform NetBox Plugin is licensed under AGPL-3.0-only; see `LICENSE`. The wheel and source distribution contain the plugin, not its third-party runtime dependencies. Installers resolve those dependencies separately.

## Runtime dependencies

The plugin directly declares `requests>=2.32.3,<3` in `pyproject.toml`. There is no Python lock file, so exact dependency versions are intentionally not stated here. The normal runtime dependency graph and license identifiers are:

| Package | Declared requirement | License | Upstream and license sources |
| --- | --- | --- | --- |
| requests | `>=2.32.3,<3` | Apache-2.0 | [Project](https://github.com/psf/requests), [license](https://github.com/psf/requests/blob/main/LICENSE) |
| certifi | `>=2023.5.7` | MPL-2.0 | [Project](https://github.com/certifi/python-certifi), [license](https://github.com/certifi/python-certifi/blob/master/LICENSE) |
| charset-normalizer | `>=2,<4` | MIT | [Project](https://github.com/jawah/charset_normalizer), [license](https://github.com/jawah/charset_normalizer/blob/master/LICENSE) |
| idna | `>=2.5,<4` | BSD-3-Clause | [Project](https://github.com/kjd/idna), [license](https://github.com/kjd/idna/blob/master/LICENSE.md) |
| urllib3 | `>=1.26,<3` | MIT | [Project](https://github.com/urllib3/urllib3), [license](https://github.com/urllib3/urllib3/blob/main/LICENSE.txt) |

These version ranges and licenses were checked against the installed package metadata in the repository's existing development environment. Optional requests extras and their dependencies are not required by the plugin and are outside this inventory.

NetBox, Django, and their dependencies are supplied by the host NetBox installation and are not bundled in the plugin distributions. The build and lint tools declared in the `dev` extra are development-only and are not runtime dependencies.

This is a dependency inventory, not a legal opinion. Review the linked license texts, including MPL-2.0's file-level copyleft terms, before distributing a combined application or vendoring any dependency.
