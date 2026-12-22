"""The tests read the pages, so `dist/` is built once before them, without the network."""

from __future__ import annotations

import subprocess
import sys

import pytest
from paths import ROOT


@pytest.fixture(scope="session", autouse=True)
def site() -> None:
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/build_blog.py"), "--offline"],
        check=True,
        capture_output=True,
    )
