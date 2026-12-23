# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Launch the interactive control room and retain Core's conventional commands."""

from __future__ import annotations

import re
from pathlib import Path

import typer
from orbit.cli.app import app as core_app
from rich.console import Console
from rich.panel import Panel

app = typer.Typer(
    no_args_is_help=False,
    invoke_without_command=True,
    help="Open the interactive Orbit control room or use scriptable commands.",
)
# Core remains the owner of scriptable operations. Copy its command registrations to keep
# ``orbit check`` and similar commands available without making Core depend on Textual.
app.registered_commands.extend(core_app.registered_commands)
console = Console()
_PROJECT_PATH_ARGUMENT = typer.Argument(..., help="New project directory to create.")
_PROJECT_NAME_OPTION = typer.Option(None, "--name", help="Python package name for the project.")


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Open the interactive control room when the operator selects no command."""
    if ctx.invoked_subcommand is None:
        from orbit_cli.control_room import run_control_room

        run_control_room()


@app.command("init")
def init_project(
    path: Path = _PROJECT_PATH_ARGUMENT,
    name: str | None = _PROJECT_NAME_OPTION,
) -> None:
    """Create a minimal Orbit application without replacing existing files."""
    target = path.expanduser().absolute()
    project_name = _project_name(name if name is not None else target.name)
    if target.exists():
        raise typer.BadParameter("destination already exists; choose a new directory")

    files = {
        ".gitignore": "__pycache__/\n*.py[cod]\n.venv/\n.pytest_cache/\n",
        "README.md": _project_readme(project_name),
        "app.py": _project_app(project_name),
        "pyproject.toml": _project_pyproject(project_name),
    }
    try:
        target.mkdir(parents=True)
    except OSError as error:
        raise typer.BadParameter(f"cannot create destination ({type(error).__name__})") from None
    created: list[Path] = []
    try:
        for filename, contents in files.items():
            destination = target / filename
            with destination.open("x", encoding="utf-8") as stream:
                created.append(destination)
                stream.write(contents)
    except OSError as error:
        for destination in created:
            destination.unlink(missing_ok=True)
        target.rmdir()
        raise typer.BadParameter(f"cannot write project files ({type(error).__name__})") from None

    console.print(
        Panel(
            f"Created [bold]{project_name}[/bold] in {target}\n\n"
            "Next: [cyan]cd "
            f"{target}[/cyan], [cyan]python -m pip install -e .[/cyan], then run "
            "[cyan]orbit check app:application[/cyan].",
            title="Orbit project ready",
            border_style="green",
        )
    )


def _project_name(value: str) -> str:
    """Normalize and validate a generated distribution name."""
    normalized = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if normalized and normalized[0].isdigit():
        normalized = f"orbit-{normalized}"
    if not normalized:
        raise typer.BadParameter(
            "provide a project name containing letters or digits", param_hint="--name"
        )
    return normalized


def _project_pyproject(project_name: str) -> str:
    """Return the package metadata for a new Orbit application."""
    return f'''[build-system]
requires = ["hatchling>=1.27"]
build-backend = "hatchling.build"

[project]
name = "{project_name}"
version = "0.1.0"
description = "An Orbit application."
requires-python = ">=3.11,<3.15"
dependencies = ["orbit-kit>=0.1.0a1,<0.2"]

[tool.hatch.build.targets.wheel]
only-include = ["app.py"]

[tool.pytest.ini_options]
testpaths = ["tests"]
'''


def _project_app(project_name: str) -> str:
    """Return a deterministic local application entry point."""
    return f'''"""Minimal Orbit application for {project_name}."""

from orbit import Application, ApplicationConfig
from orbit.asgi import Request, Response
from orbit.runtime import Runtime

application = Application(ApplicationConfig(name="{project_name}"))

@application.router.route("/health", name="health")
async def health(_request: Request) -> Response:
    return Response.json({{"status": "ok"}})

runtime = Runtime(application)
'''


def _project_readme(project_name: str) -> str:
    """Return the quickstart for the generated project."""
    return f"""# {project_name}

## Quickstart

Install the project and its Orbit Kit dependency in a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install -e .
orbit check app:application
orbit serve app:runtime --reload
```

`orbit check` validates the local composition without contacting external providers. The generated
`GET /health` route responds with `{{"status":"ok"}}`; the development server runs the same ASGI
application exposed by `runtime`.
"""
