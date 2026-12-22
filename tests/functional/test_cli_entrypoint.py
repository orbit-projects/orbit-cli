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
"""Exercise the installed command owned by the Orbit CLI distribution."""

import subprocess
import sys
from pathlib import Path


def test_installed_command_imports_application_from_working_directory(tmp_path: Path) -> None:
    """The unified executable loads a trusted app from the caller's current directory."""
    (tmp_path / "local_application.py").write_text(
        "from orbit import Application, ApplicationConfig\n"
        'application = Application(ApplicationConfig(name="local-console"))\n',
        encoding="utf-8",
    )
    result = subprocess.run(
        [str(Path(sys.executable).with_name("orbit")), "check", "local_application:application"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "valid" in result.stdout
