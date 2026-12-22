"""`scripts/check-links.py`: a link of the site that lands nowhere is found."""

from __future__ import annotations

import importlib.util
import tempfile
from pathlib import Path

from paths import ROOT

spec = importlib.util.spec_from_file_location("check_links", ROOT / "scripts/check-links.py")
assert spec and spec.loader
check_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_links)


def test_a_missing_page_and_a_missing_anchor_are_said() -> None:
    with tempfile.TemporaryDirectory() as folder:
        site = Path(folder)
        (site / "a").mkdir()
        (site / "a/index.html").write_text('<h2 id="here">x</h2>', encoding="utf-8")
        (site / "index.html").write_text(
            '<a href="a/#here">1</a><a href="/a/">2</a><a href="https://the-ponos.app/a/">3</a>'
            '<a href="https://example.org/no">4</a><a href="mailto:x@example.org">5</a>'
            '<a href="a/#gone">6</a><img src="no.webp">',
            encoding="utf-8",
        )
        assert check_links.broken(site) == [
            "index.html: a/#gone (no such anchor)",
            "index.html: no.webp",
        ]
