#!/usr/bin/env python3
"""Every link of the site built in `dist/`, followed: its own offline, the others on the network.

    python3 scripts/check-links.py              the links between the site's pages and files,
                                                anchors included: no network, run by the CI
    python3 scripts/check-links.py --external   also asks every other address whether it still answers

Build first (`python3 scripts/build_blog.py`). The external links need the network, which
never stands between a pull request and `main`: a host down for an hour is not a reason to
refuse a commit. `links.yml` asks them once a week — uvicorn left www.uvicorn.org for
uvicorn.dev, and the link kept pointing at a name nobody resolves any more.

An external link is dead when its host does not answer, or answers 404, 410 or 5xx. A
401, 403 or 429 is a site that turns robots away, not a missing page: it is printed, and
does not fail the run. The addresses the pages give as examples or as a local console are
not links to anything, and are skipped by `SKIPPED`. Only the standard library.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import html
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SITE = "https://the-ponos.app"
PAGES = ["README.md", "dist/**/*.html", "dist/llms.txt"]
LINK = re.compile(r"https?://[^\s)\"'<>`\]]+")
SKIPPED = re.compile(
    r"//(127\.0\.0\.1|localhost)[:/]"
    r"|example\.com|…|\.\.\.|<|/owner/repo|/you/|/your-"
    # origins the site preconnects to, and an API base: no page lives there
    r"|^https://fonts\.(googleapis|gstatic)\.com/?$|^https://raw\.githubusercontent\.com/$"
    r"|^https://openrouter\.ai/api/v1$"
)
REFUSING = {401, 403, 429}
AGENT = (
    "Mozilla/5.0 (compatible; ponos-website-links; +https://github.com/hermez-agency/ponos-website)"
)


def links() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for pattern in PAGES:
        for page in sorted(ROOT.glob(pattern)):
            for match in LINK.finditer(page.read_text(encoding="utf-8")):
                url = html.unescape(match.group()).rstrip(".,;:").split("#")[0]
                # The site's own addresses are followed in dist/, not on the network.
                if url and not url.startswith(SITE) and not SKIPPED.search(url):
                    found.setdefault(url, []).append(str(page.relative_to(ROOT)))
    return found


def status(url: str) -> int | str:
    """The HTTP status of `url`, or why nothing answered; a HEAD first, a GET if refused."""
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": AGENT})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return int(response.status)
        except urllib.error.HTTPError as error:
            if method == "GET" or error.code not in {*REFUSING, 404, 405}:
                return error.code
        except (urllib.error.URLError, OSError) as error:
            reason = getattr(error, "reason", error)
            return str(reason)
    return "no answer"


class _Page(HTMLParser):
    """The addresses a page points at, and the anchors it offers."""

    def __init__(self, text: str) -> None:
        super().__init__()
        self.links: list[str] = []
        self.anchors: set[str] = set()
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if not value:
                continue
            if name == "id" or (tag == "a" and name == "name"):
                self.anchors.add(value)
            elif name in ("href", "src", "poster") or name.startswith(("data-light", "data-dark")):
                self.links.append(value)
            elif name in ("srcset", "data-poster-light", "data-poster-dark"):
                self.links += [part.split()[0] for part in value.split(",") if part.strip()]


def _target(page: Path, link: str, root: Path) -> tuple[Path, str] | None:
    """The file of `root` a link of `page` lands on, and its anchor; None if it leaves the site."""
    if link == SITE or link.startswith(f"{SITE}/"):
        link = link.removeprefix(SITE) or "/"
    elif re.match(r"[a-z][a-z0-9+.-]*:|//", link):
        return None
    address, _, anchor = link.partition("#")
    path = urllib.parse.unquote(address.split("?", 1)[0])
    if not path:
        return page, anchor
    target = root / path.lstrip("/") if path.startswith("/") else page.parent / path
    if target.is_dir():
        target = target / "index.html"
    return target, anchor


def broken(root: Path) -> list[str]:
    """Each link between the site's own pages that lands nowhere, with the page it is on."""
    pages = {p: _Page(p.read_text(encoding="utf-8")) for p in sorted(root.rglob("*.html"))}
    found: list[str] = []
    for page, parsed in pages.items():
        for link in parsed.links:
            landing = _target(page, link, root)
            if landing is None:
                continue
            target, anchor = landing
            if not target.is_file():
                found.append(f"{page.relative_to(root)}: {link}")
            elif anchor and target.suffix == ".html":
                there = pages.get(target) or pages.get(target.resolve())
                if there is None:
                    there = _Page(target.read_text(encoding="utf-8"))
                if urllib.parse.unquote(anchor) not in there.anchors:
                    found.append(f"{page.relative_to(root)}: {link} (no such anchor)")
    return found


def external() -> int:
    found = links()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        answers = dict(zip(found, pool.map(status, found), strict=True))
    dead = 0
    for url, answer in sorted(answers.items()):
        if isinstance(answer, int) and answer < 400:
            continue
        refusing = answer in REFUSING
        dead += not refusing
        where = ", ".join(sorted(set(found[url])))
        print(f"{'refused' if refusing else 'dead'}: {url} ({answer}) — {where}")
    print(f"{len(answers)} links, {dead} dead")
    return 1 if dead else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--external", action="store_true", help="also ask the other sites")
    args = parser.parse_args()
    if not (DIST / "index.html").is_file():
        print("dist/ is not built: python3 scripts/build_blog.py", file=sys.stderr)
        return 1
    missing = broken(DIST)
    for line in missing:
        print(f"broken: {line}")
    print(f"{len(missing)} broken links between the site's pages")
    failed = external() if args.external else 0
    return 1 if missing or failed else 0


if __name__ == "__main__":
    sys.exit(main())
