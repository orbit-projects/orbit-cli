# Development

Install the package and its development tools in a virtual environment:

```bash
python -m pip install -e ../orbit-core -e '.[dev]'
pytest --cov=orbit_cli --cov-report=term-missing
ruff check .
ruff format --check .
mypy
python -m pip install --upgrade 'setuptools>=84.1.0'
pip-audit --skip-editable --progress-spinner off
python -m build
```

Supported Python versions are 3.11 through 3.14. Changes to keyboard, mouse, prompts, or plugin
dispatch should include Textual pilot tests. Keep provider-specific behavior in its package and
test this package against the public Core extension contract.

## Release readiness

Before publishing a release, verify the exact source revision and built package:

- Require hosted Python 3.11–3.14 CI, dependency audit, and wheel/source builds on the release
  commit. CI installs the built wheel and source distribution into separate temporary targets
  without resolving dependencies and verifies imports from those targets. Also install the wheel
  in a clean environment with its published Core dependency and check that the `orbit` entry point
  resolves from this distribution before publishing.
- Inspect archive contents and metadata, including `Requires-Python`, the Core compatibility range,
  license files, and the console script. Ensure workspace-only editable paths and development tools
  are absent from runtime metadata.
- Preserve CLI coverage for command dispatch, bounded diagnostics, scripting output and exit codes,
  scaffold generation, update/upgrade behavior, and interactive UI paths where supported. Pilot
  tests cover terminal interactions; they do not establish provider integrations or deployment
  behavior.
- Review the command tree and documented support boundaries against Core's public extension API.
  The CLI owns the `orbit` executable; provider-specific commands and credential behavior remain in
  their owning packages.
- Check README installation instructions, changelog, version metadata, and supported Python range
  against the release artifact. Test the published install path after Core is available from its
  registry; workspace editable installation is not evidence for that path.
