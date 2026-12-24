# Orbit CLI

<div align="center">

Interactive, keyboard and mouse driven control room for Orbit applications.

[![CI](https://github.com/orbit-projects/orbit-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/orbit-projects/orbit-cli/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

</div>

`orbit-cli` is the operator interface for the Orbit ecosystem. Developers write application and
plugin code as usual, then use `orbit` to inspect and operate the local application through
menus, keyboard navigation, mouse clicks, typed prompts, and bounded activity feeds. Core and
enabled plugins own the operations; this package owns the terminal experience and is the sole
distribution that installs the `orbit` console executable.

Start a project with `orbit init my-service`. The command creates a minimal application, a
`pyproject.toml` that depends on `orbit-kit`, and a quickstart. It refuses to overwrite an existing
destination. From the new directory, install the project and run `orbit check app:application`.
For unpublished workspace packages, follow the [editable workspace quickstart](docs/cli/README.md#install-from-an-orbit-workspace-checkout).

```bash
python -m pip install -e ../orbit-core -e .
orbit
```

This workspace install uses the sibling Core checkout. After both distributions are published,
install the `orbit-projects-cli` distribution from the configured package index instead. The
`orbit` command and the `orbit_cli` Python import namespace remain unchanged.

## Supported versions

The Python package supports Python 3.11 through 3.14. The CLI is currently in alpha; install it
from the configured package index when available or use the editable workspace installation above.
See the [development guide](docs/development/README.md) for the supported version matrix and local
validation commands.

## Scope and non-goals

The CLI owns terminal interaction, project scaffolding, and dispatch for Core commands and
explicitly registered plugin actions. It inspects and operates on a trusted application running in
the local process. It does not discover arbitrary installed plugins, implement provider-specific
service behavior or authorization policy, or deploy and manage remote applications. Provider
packages and Core remain responsible for those contracts and operations.

The control room loads an explicit local `module:attribute` target. It can inspect Core
composition, configuration, routes, services, tasks, events, health, diagnostics, and registered
plugin operations. Sensitive inputs use masked fields. Destructive plugin actions require an
additional confirmation. Core's scriptable operations remain available as `orbit check`,
`orbit inspect`, `orbit health`, and related commands.

Plugin packages add domain behavior by exposing validated `ControlAction` values from their
registered Core plugin. Core owns that stable, UI-neutral contract; plugins own provider SDKs,
credentials, transport, and operation semantics. The CLI never discovers or activates arbitrary
installed packages while opening a project.

This package is alpha. See the [documentation index](docs/README.md), [contribution guide](CONTRIBUTING.md),
and [security policy](SECURITY.md) before contributing.

Licensed under Apache-2.0.
