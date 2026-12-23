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
"""Cover the CLI's project creation workflow."""

import subprocess
import sys
from pathlib import Path

from typer.testing import CliRunner

from orbit_cli.app import app


def test_init_creates_a_checkable_application(tmp_path: Path) -> None:
    """A generated local project supports the documented validation command."""
    project = tmp_path / "sample-service"

    result = CliRunner().invoke(app, ["init", str(project)])

    assert result.exit_code == 0, result.output
    assert "orbit check app:application" in result.output
    assert (project / ".gitignore").is_file()
    assert 'name = "sample-service"' in (project / "pyproject.toml").read_text()
    app_source = (project / "app.py").read_text()
    assert 'route("/health", name="health")' in app_source
    check = subprocess.run(
        [str(Path(sys.executable).with_name("orbit")), "check", "app:application"],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert check.returncode == 0, check.stderr
    assert "valid" in check.stdout


def test_init_refuses_to_replace_existing_destination(tmp_path: Path) -> None:
    """Scaffolding leaves an existing project and all its files untouched."""
    project = tmp_path / "existing"
    project.mkdir()
    existing_file = project / "README.md"
    existing_file.write_text("user content", encoding="utf-8")

    result = CliRunner().invoke(app, ["init", str(project)])

    assert result.exit_code != 0
    assert existing_file.read_text(encoding="utf-8") == "user content"
    assert sorted(path.name for path in project.iterdir()) == ["README.md"]


def test_init_accepts_an_explicit_project_name(tmp_path: Path) -> None:
    """The package name can differ from the destination directory name."""
    project = tmp_path / "service"

    result = CliRunner().invoke(app, ["init", str(project), "--name", "9 Billing API"])

    assert result.exit_code == 0, result.output
    assert 'name = "orbit-9-billing-api"' in (project / "pyproject.toml").read_text()


def test_init_rejects_a_project_name_without_letters_or_digits(tmp_path: Path) -> None:
    """Invalid explicit names fail before the destination is created."""
    project = tmp_path / "service"

    result = CliRunner().invoke(app, ["init", str(project), "--name", "---"])

    assert result.exit_code != 0
    assert not project.exists()
