# Changelog

All notable changes to Orbit CLI are documented here.

## [Unreleased]

### Added

- Install the built wheel and source distribution into isolated targets and import the installed
  package in CI.
- Document the editable package installation needed to run a scaffolded application from an
  unpublished Orbit workspace checkout.
- Give scaffolded applications a local `/health` route for the documented development-server
  quickstart.
- `orbit init` scaffolds a minimal Orbit Kit application with a safe no-overwrite default and a
  local validation quickstart.
- Initial alpha package with a keyboard and mouse driven local control room, typed plugin action
  forms, masked secret inputs, destructive-action confirmation, Core inspection feeds, and local
  Uvicorn development-server supervision.
- Top-level scriptable Core commands remain available when this package is installed; Core's
  operator action contract stays in `orbit-core` and has no terminal UI dependencies.
- This package is the sole owner of the installed `orbit` console executable; Core-only installs
  require `orbit-projects-cli` or the default `orbit-kit` distribution to use the command.
- Plugin control actions use Core's bounded Pydantic contract; the CLI owns their terminal
  rendering and never treats a destructive-action prompt as provider authorization.

### Fixed

- Keep a control-room session bound to one loaded application so switching targets cannot orphan
  its activity feed or development server.
- Set pytest-asyncio's fixture loop scope explicitly to avoid relying on a changing plugin default.
