# Interactive control room

## Project scaffolding

Create a minimal local project with:

```bash
orbit init my-service
cd my-service
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
orbit check app:application
orbit serve app:runtime --reload
curl http://127.0.0.1:8000/health
```

`orbit init` writes `app.py`, package metadata, a README, and a Python `.gitignore`. The generated
application has no provider dependencies and can be validated without provider access. Its `GET
/health` route returns `{"status":"ok"}`. The command
normalizes the directory name into a Python distribution name; `--name` can set that name
explicitly. It fails when the destination already exists and does not replace existing files.

### Install from an Orbit workspace checkout

The regular quickstart assumes `orbit-kit` is available from the configured package index or is
already installed. To use the unpublished workspace packages, run these commands from the Orbit
workspace root, where `orbit-core`, `orbit-cli`, and `orbit-kit` are sibling directories:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e ./orbit-core -e ./orbit-cli -e ./orbit-kit
orbit init ./my-service
cd my-service
python -m pip install -e .
orbit check app:application
orbit serve app:runtime --reload
curl http://127.0.0.1:8000/health
```

The editable Orbit packages satisfy the generated application's `orbit-kit` dependency without
requiring an alpha release from a package index.

Run `orbit` with no arguments. Select a local application target such as
`examples.minimal.app:runtime`, then use arrow keys and Enter or click menu items. The target
imports trusted local Python code. It describes the selected local process, not a remote worker.
One control-room session selects one application; restart the room to inspect a different project.

The control room provides Core overview and validation, services and route inspection, plugin
inventory, redacted configuration, task and event metadata, a health/diagnostics activity feed,
and local Uvicorn development-server controls. Enabled plugin actions appear in the same menu.
Actions may declare text, integer, boolean, secret, and choice inputs. Secret fields are masked;
Core does not echo them. An action that changes or deletes state must set `destructive=True`, which
causes a second confirmation screen with Cancel focused by default.

## Plugin contributions

Plugins expose a tuple of `orbit.plugins.ControlAction` values as `control_actions`. Each action
has a bounded identifier, title, description, async handler, optional input declarations, and
destructive flag. Handlers receive a detached mapping of validated primitive input values and
return an optional bounded `ControlResult`. The contract has no Textual or Rich dependency.

Handlers must keep provider work bounded, close resources they own, and avoid secret values in
logs, errors, and returned summaries. Errors are reported by safe exception type; raw provider
messages and tracebacks are not displayed. The UI invokes only actions on enabled plugins
registered by the selected application.

For an optional secret-provider access check, install `orbit-secrets[control]` and attach its
`secret_provider_control_actions(provider)` result to an explicitly registered plugin. The CLI
then displays the masked reference form and the provider's immutable version without displaying
or saving secret values. The helper resolves secret bytes to validate access, so use it only for
deliberate local checks; Python cannot guarantee zeroization. See the
[`orbit-secrets` integration guide](https://github.com/orbit-projects/orbit-secrets/blob/main/docs/operations/cli.md).

For example, a provider plugin can contribute a read-only connectivity check without adding a
dependency on the terminal UI:

```python
from collections.abc import Mapping

from orbit.plugins import ControlAction, ControlResult, Plugin


class SearchPlugin(Plugin):
    control_actions = ()

    def __init__(self, client) -> None:
        self._client = client

        async def check_connection(_: Mapping[str, object]) -> ControlResult:
            await self._client.ping()
            return ControlResult("Search provider is reachable")

        self.control_actions = (
            ControlAction(
                id="check-connection",
                title="Check search connection",
                description="Send a read-only health request to the configured provider.",
                handler=check_connection,
            ),
        )
```

Actions should be short, read-only by default, and close any temporary resources they create. If
an action changes external state, declare its inputs and set `destructive=True` so the control
room asks for confirmation. Keep authorization checks in the provider operation itself.

## Scriptable operations

Named Core commands remain available at the top level for scripts and automation:

```bash
orbit --help
orbit check examples.minimal.app:application
orbit diagnostics-watch examples.minimal.app:application --interval 5
```

Use an explicit target. Inspection and health commands do not contact a remote deployment.
Remote privileged operations require an authenticated API owned by the relevant capability.
