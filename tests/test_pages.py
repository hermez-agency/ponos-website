"""The site's pages as published: the home, its five languages, its links and its icons."""

from __future__ import annotations

import gzip
import html
import json
import re

from paths import DIST, PONOS, ROOT
from website import common


def _searched(pattern: str, text: str, flags: int = 0) -> re.Match[str]:
    """`re.search` where the test expects a match: none is a failure, said with its pattern."""
    found = re.search(pattern, text, flags)
    assert found is not None, pattern
    return found


LANDING = DIST / "index.html"


def test_dist_holds_the_site_and_nothing_written_for_the_team() -> None:
    """Everything under `public/` is served by GitHub Pages, at the-ponos.app.

    A file dropped there is a public address at the next build, whether a page
    links it or not. Ponos's technical audit of October 2026 sat in such a folder, served raw, with its security
    findings and its links to internal tickets. Notes, audits and plans live in
    `notes/`; a new file at the root of the site is added to this list on purpose.
    """
    files = [path.relative_to(ROOT) for path in DIST.rglob("*") if path.is_file()]
    markdown = [str(path) for path in files if path.suffix.lower() == ".md"]
    assert not markdown, (
        f"public/ and dist/ are the public site, and these are not pages of it: {markdown}"
    )
    site = {
        ".nojekyll", "404.html", "apple-touch-icon.png", "architecture.png",
        "architecture.webp", "blog", "changelog", "chat", "compare", "console", "de", "docs", "es", "events.js", "favicon.ico", "fr",
        "guides", "help", "hero", "index.html", "install", "legal", "llms.txt", "mascot", "media", "nav.css", "nav.js", "newsletter.js", "privacy", "product",
        "pt-br", "robots.txt", "safety", "sitemap.xml", "tokens.css", "use-cases",
    }  # fmt: skip
    unknown = sorted({path.parts[1] for path in files if len(path.parts) > 1} - site)
    assert not unknown, (
        f"public/ and dist/ are the public site — is this meant to be served? {unknown}"
    )


def test_every_page_of_the_site_counts_the_events_its_list_names() -> None:
    """The site's Umami events are listed in `notes/site-events.md`, and kept.

    A page without `events.js` counts its visits and none of its gestures; an
    event sent and not listed is a name nobody reads in Umami; one listed and
    no longer sent is a series that stopped without anyone deciding it.
    """
    pages = [
        *[ROOT / path for path in LANDINGS],
        *sorted(DIST.glob("**/blog/**/index.html")),
        *sorted(DIST.glob("**/compare/**/index.html")),
        *sorted(DIST.glob("**/use-cases/**/index.html")),
        *sorted(DIST.glob("**/safety/index.html")),
        *sorted(DIST.glob("**/chat/index.html")),
        *sorted(DIST.glob("**/help/**/index.html")),
        *sorted(DIST.glob("**/product/**/index.html")),
        *sorted(DIST.glob("**/guides/**/index.html")),
        *sorted(DIST.glob("**/changelog/index.html")),
        *sorted((DIST / "docs").glob("**/index.html")),
    ]
    for page in pages:
        html = page.read_text(encoding="utf-8")
        assert re.search(r'<script src="(\.\./|/)?events\.js" defer></script>', html), (
            f"{page.relative_to(ROOT)} does not load events.js"
        )
    script = "".join(
        (DIST / name).read_text(encoding="utf-8") for name in ("events.js", "newsletter.js")
    )
    sent = set(re.findall(r"\b(?:track|mark)\([^'()]*'([a-z-]+)'", script))
    for page in pages:
        sent |= set(re.findall(r'data-umami-event="([a-z-]+)"', page.read_text(encoding="utf-8")))
    listed = set(
        re.findall(
            r"^\| `([a-z-]+)` \|", (ROOT / "notes/site-events.md").read_text(encoding="utf-8"), re.M
        )
    )
    assert sent == listed, (
        f"sent but not listed: {sorted(sent - listed)}; listed but not sent: {sorted(listed - sent)}"
    )
    assert {
        "copy-install",
        "copy-mcp",
        "film-play",
        "film-pause",
        "hero-step",
        "outbound",
        "faq-open",
    } <= sent
    assert {"star", "help-open", "help-gesture", "community", "newsletter-signup"} <= sent


def test_the_landing_page_opens_on_ponos_and_tells_the_loop_in_seven_sections() -> None:
    """Seven sections at most, the first one Ponos and the promise.

    Seventeen sections at the same level is a manual, and the manual is the
    README: the site says the promise, the loop, the proof that Ponos builds
    itself, the four kinds of task, the console, the price and the install, and
    links the rest.
    """
    page = LANDING.read_text(encoding="utf-8")
    sections = re.findall(r"<section\b[^>]*>", page)
    assert 0 < len(sections) <= 7, f"{len(sections)} sections — the site is a manual again"
    hero = page.split("<section", 2)[1]
    assert 'id="top"' in hero.split(">", 1)[0], "the page does not open on its hero"
    assert 'data-scene="hero/scene.js"' in hero and "Ponos" in hero, (
        "Ponos is not on the first screen"
    )
    assert "Write the ticket." in hero and "It comes back done." in hero, (
        "the promise is not the headline"
    )
    description = _searched(r'<meta name="description" content="([^"]*)"', page).group(1)
    assert description.startswith("Write the ticket. It comes back done."), (
        "the promise left the description"
    )
    assert "It comes back done." in (DIST / "llms.txt").read_text(encoding="utf-8")


# Every landing page, from `common.HOME_LANGS`: its file, and its address.
LANDINGS = {
    f"dist/{home.folder}index.html": f"https://the-ponos.app/{home.folder}"
    for home in common.HOME_LANGS.values()
}


SEARCHED_PAGES = {
    "dist/index.html": ("en", ("kanban", "on your machine", "open source", "say yes")),
    "dist/fr/index.html": ("fr", ("kanban", "sur ta machine", "open source", "ton oui")),
    "dist/de/index.html": ("de", ("kanban", "auf deinem Rechner", "open source", "dein Ja")),
    "dist/es/index.html": ("es", ("kanban", "en tu máquina", "open source", "tu sí")),
    "dist/pt-br/index.html": ("pt-BR", ("kanban", "na sua máquina", "open source", "seu sim")),
    "dist/blog/index.html": ("en", ("kanban", "on your machine", "open source")),
    "dist/fr/blog/index.html": ("fr", ("kanban", "sur ta machine", "open source")),
}


def _structured_data(page: str) -> dict[str, dict[str, object]]:
    """Each JSON-LD block of a page, by its `@type` — one block that does not parse fails."""
    blocks = re.findall(r'<script type="application/ld\+json">\n(.*?)\n</script>', page, re.S)
    found: dict[str, dict[str, object]] = {}
    for block in blocks:
        data = json.loads(block)
        assert data["@context"] == "https://schema.org", data
        found[data["@type"]] = data
    return found


def test_the_home_and_the_blog_are_titled_with_the_words_people_search() -> None:
    """« Write the ticket. It comes back done. » is the headline, not what anyone types.

    The audit of 16/12/2026: a search for « Ponos Claude Code » found no page of
    the site, and the name Ponos is worn by other brands. The `<title>`, the
    previews (`og:`, `twitter:`) and `llms.txt` now say Claude Code and the
    category; the description says tickets on a kanban, on your machine, open
    source, and the yes that ships nothing without it — the promise stays the H1
    and opens the description.
    """
    for path, (lang, words) in SEARCHED_PAGES.items():
        page = (ROOT / path).read_text(encoding="utf-8")
        title = html.unescape(_searched(r"<title>(.*?)</title>", page).group(1))
        assert len(title) <= 60 and "Claude Code" in title, f"{path}: {title!r}"
        description = html.unescape(
            _searched(r'<meta name="description" content="([^"]*)"', page).group(1)
        )
        assert 120 <= len(description) <= 160, f"{path}: {len(description)} characters"
        for word in ("Claude Code", *words):
            assert word.lower() in description.lower(), f"{path}: no {word!r} in the description"
        for tag in ('property="og:title"', 'name="twitter:title"'):
            assert (
                html.unescape(_searched(rf'<meta {tag} content="([^"]*)"', page).group(1)) == title
            ), f"{path}: {tag} is not the title"
        for tag in ('property="og:description"', 'name="twitter:description"'):
            assert (
                html.unescape(_searched(rf'<meta {tag} content="([^"]*)"', page).group(1))
                == description
            ), f"{path}: {tag} is not the description"
        assert f'<html lang="{lang}">' in page
    for path in LANDINGS:
        page = (ROOT / path).read_text(encoding="utf-8")
        assert any("Claude Code" in h2 for h2 in re.findall(r"<h2[^>]*>(.*?)</h2>", page, re.S)), (
            f"{path}: no H2 says Claude Code"
        )
    first = (DIST / "llms.txt").read_text(encoding="utf-8").splitlines()[0]
    assert first.startswith("# Ponos") and "Claude Code" in first, first


def test_every_page_of_the_site_has_one_h1() -> None:
    for page in sorted(DIST.rglob("*.html")):
        count = len(re.findall(r"<h1\b", page.read_text(encoding="utf-8")))
        assert count == 1, f"{page.relative_to(ROOT)}: {count} H1"


def test_the_home_tells_a_search_engine_who_makes_ponos_and_which_site_it_is() -> None:
    """`SoftwareApplication`, `Organization` (Hermez) and `WebSite`, tied by their `@id`.

    A rich-results reader takes each block on its own: the product names its
    maker and its site by the same `@id` the two other blocks declare, so the
    three read as one graph rather than three strangers.
    """
    for path, url in LANDINGS.items():
        page = (ROOT / path).read_text(encoding="utf-8")
        data = _structured_data(page)
        assert {"SoftwareApplication", "Organization", "WebSite", "FAQPage"} <= set(data), (
            f"{path}: {sorted(data)}"
        )
        organization, site, app = data["Organization"], data["WebSite"], data["SoftwareApplication"]
        assert organization["name"] == "Hermez" and organization["url"] == "https://hermez.dev"
        assert site["name"] == "Ponos" and site["url"] == "https://the-ponos.app/"
        assert site["publisher"] == {"@id": organization["@id"]}
        author = app["author"]
        assert isinstance(author, dict) and author["@id"] == organization["@id"]
        assert app["isPartOf"] == {"@id": site["@id"]} and app["url"] == url
        language = _searched(r'<html lang="([\w-]+)">', page).group(1)
        assert site["inLanguage"] == language
        assert site["description"] == html.unescape(
            _searched(r'<meta name="description" content="([^"]*)"', page).group(1)
        )
    for path in ("dist/blog/index.html", "dist/fr/blog/index.html"):
        data = _structured_data((ROOT / path).read_text(encoding="utf-8"))
        assert {"Blog", "BreadcrumbList"} <= set(data), f"{path}: {sorted(data)}"
        blog = data["Blog"]
        assert (
            "Claude Code" in str(blog["name"])
            and isinstance(blog["publisher"], dict)
            and blog["publisher"]["name"] == "Hermez"
        )


def test_the_console_opens_on_its_film_with_ponos_going_round_under_it() -> None:
    """The film is the first tab of the Console section, the decision drawn apart in the loop.

    It was the hero's picture until the scene took its place: « See it in action » leads to
    it. Ponos under it goes round idle, working, success from the film's own clock — resting
    on success without script or motion. The loop under it draws its third gesture, yours,
    apart — the console's own two buttons named in it.
    """
    for file in (LANDING, DIST / "fr/index.html"):
        page = file.read_text(encoding="utf-8")
        console = page.split('<section id="console">', 1)[1].split("</section>", 1)[0]
        tabs = re.findall(r'role="tab"[^>]*id="([\w-]+)"[^>]*aria-selected="(\w+)"', console)
        assert tabs[0] == ("tab-film", "true"), f"{file.name}: the film is not the first tab"
        assert [on for _, on in tabs[1:]] == ["false"] * 4, f"{file.name}: {tabs}"
        panel = _searched(r'<div class="film" id="shot-film"[^>]*data-state="(\w+)"', console)
        assert panel.group(1) == "success", "without script, the film is not at the result"
        assert '<ponos-robot id="film-bot" state="success"' in console
        assert console.index('id="loop-film"') < console.index('<ponos-robot id="film-bot"'), (
            "Ponos is not under the film"
        )
        states = re.findall(r'<li data-for="(\w+)">', console)
        assert states == ["idle", "working", "success"], f"the film's round: {states}"
        script = page.split("<script>\n(function", 1)[1]
        assert "['idle', 'working', 'success']" in script, (
            "the robot no longer follows the film's three states"
        )
        loop = page.split('<section id="loop">', 1)[1].split("</section>", 1)[0]
        steps = re.findall(r'<li class="step( key)?">', loop)
        assert len(steps) == 4 and [bool(key) for key in steps] == [False, False, True, False], (
            f"{file.name}: the third gesture, the decision, is not the one drawn apart"
        )
        decision = loop.split('<li class="step key">', 1)[1].split("</li>", 1)[0]
        assert "<em>Validate</em>" in decision and "<em>Run again</em>" in decision, (
            "the decision has lost one of the console's two buttons"
        )
    # The console's own words, so the page does not promise a button that is not there.
    bits = (PONOS / "frontend/src/components/console/ticket-bits.tsx").read_text(encoding="utf-8")
    assert 't("Validate and publish")' in bits and 't("Run again")' in bits


def test_the_first_screen_shows_the_scene_the_benefit_and_the_install() -> None:
    """Title, one sentence, two buttons, one line, and the scene: nothing more.

    The hero said the same things the page says again under it: the count of pull
    requests, the install command. It keeps one sentence that names Claude Code;
    the main button copies the install command — on a phone, where nobody
    installs, it sends the link instead; *See it in action* is the second one,
    and leads to the console's film right under it; one line says where it runs. The
    console is filmed by `scripts/film-console.mjs`, light and dark, in French on
    the French page and in English elsewhere. The page paints its poster — the
    theme's only, from the stylesheet — and fetches the film once loaded, started
    by the script, never by an `autoplay` the browser would honour before the
    page could ask whether motion is welcome.
    """
    for file, prefix, film in (
        (LANDING, "", "en"),
        (DIST / "fr/index.html", "../", "fr"),
        (DIST / "de/index.html", "../", "en"),
    ):
        page = file.read_text(encoding="utf-8")
        order = re.findall(r'<section\b[^>]*\bid="([^"]+)"', page)
        assert order[:3] == ["top", "console", "loop"], f"the console left the hero: {order}"
        assert "board-demo" not in page and 'id="board"' not in page, "the schematic board is back"
        hero = page.split('<section class="hero" id="top">', 1)[1].split("</section>", 1)[0]
        assert "harness" not in hero and "harnais" not in hero, f"{file.name}: the old tagline"
        assert "<strong>Claude Code</strong>" in hero, f"{file.name}: Claude Code is not named"
        cta = hero.split('<div class="cta">', 1)[1].split("</div>", 1)[0]
        buttons = re.findall(r'<(?:a|button) class="btn ([^"]+)"[^>]*\bid="([\w-]+)"', cta)
        assert buttons[:2] == [
            ("btn-primary btn-lg get", "copy-install"),
            ("btn-primary btn-lg send", "send-link"),
        ], f"{file.name}: the main button is not the install: {buttons}"
        assert re.search(
            r'<a class="btn btn-outline btn-lg" href="#console" data-umami-event="see-in-action"',
            cta,
        ), f"{file.name}: See it in action is not the second button"
        assert 'href="mailto:?subject=' in cta and "the-ponos.app%2Finstall" in cta
        assert "navigator.share" in page, "a phone does not get the share sheet"
        line = _searched(r'<p class="platforms">(.*?)</p>', hero).group(1)
        assert "MIT" in line and 'href="#windows"' in line, f"{file.name}: {line}"
        assert "data-pr" not in hero, f"{file.name}: the count is said twice"
        assert "<video" not in hero, f"{file.name}: the film is back in the hero"
        console = page.split('<section id="console">', 1)[1].split("</section>", 1)[0]
        video = _searched(r"<video\b[^>]*>", console, re.S).group(0)
        for attribute in ("muted", "loop", "playsinline", 'preload="none"'):
            assert re.search(rf"\s{attribute}(?=[\s>])", video), f"the film is not {attribute}"
        assert "autoplay" not in video, "the film starts before the page can ask about motion"
        assert " poster=" not in video, "the light poster is fetched on a dark page too"
        style = page.split("<style>", 1)[1].split("</style>", 1)[0]
        for theme in ("light", "dark"):
            assert f"url({prefix}media/console-loop-{film}-{theme}-poster.webp)" in style, (
                f"{file.name}: the {theme} poster is not the frame's background"
            )
            for attribute, name in (
                (f"data-{theme}", f"console-loop-{film}-{theme}.mp4"),
                (f"data-poster-{theme}", f"console-loop-{film}-{theme}-poster.webp"),
            ):
                assert f'{attribute}="{prefix}media/{name}"' in video, (
                    f"the {theme} film lacks {attribute}"
                )
                media = DIST / "media" / name
                assert media.exists(), (
                    f"public/media/{name} is missing — Ponos, scripts/film-console.mjs"
                )
                limit = 2_000_000 if name.endswith(".mp4") else 60_000
                assert media.stat().st_size < limit, (
                    f"public/media/{name} is too heavy for the first screen"
                )
            cues = [
                float(at)
                for at in _searched(rf'data-cues-{theme}="([^"]+)"', video).group(1).split()
            ]
            assert len(cues) == 3 and cues[0] == 0 and cues == sorted(cues), (
                f"one cue per state, in order: {cues}"
            )
        loop = page.split('<section id="loop">', 1)[1].split("</section>", 1)[0]
        assert len(re.findall(r'<li class="step[ "]', loop)) == 4, "the four gestures are gone"
    script = (PONOS / "scripts/film-console.mjs").read_text(encoding="utf-8")
    assert "film.json" in script, "the film's script no longer writes the cues for the page"
    assert "scripts/film-console.mjs" in (ROOT / "AGENTS.md").read_text(encoding="utf-8"), (
        "the command that films the console is not documented"
    )


def test_the_heros_scene_tells_the_films_ticket_and_weighs_what_it_may() -> None:
    """One ticket for the scene and the film, in five languages, for 250 KB at most.

    The scene is WebGL, so what it falls back on is held here: the picture of each beat, in
    each language, theme and shape of screen, light enough to be the first thing painted. The
    cost and the numbers are the film's, and no colour is written in the scene.
    """
    for code, home in common.HOME_LANGS.items():
        page = (DIST / home.folder / "index.html").read_text(encoding="utf-8")
        hero = page.split('<section class="hero" id="top">', 1)[1].split("</section>", 1)[0]
        words = json.loads(
            _searched(r'<script type="application/json">(.*?)</script>', hero, re.S).group(1)
        )
        assert words["request"] == "PR #42" and words["time"] == "6 min"
        assert re.search(r"0[.,]84", words["cost"]), f"{code}: {words['cost']}"
        assert words["id"] == ("SV-1" if code == "fr" else "LP-1"), "not the film's number"
        told = _searched(r'<div class="stage" role="img" aria-label="([^"]+)"', hero).group(1)
        for said in (words["title"], words["cost"], words["validate"], words["done"]):
            assert said in html.unescape(told), f"{code}: the description does not say {said!r}"
        beats = re.findall(r'<input type="radio" name="hero-step" value="(\w+)"', hero)
        assert beats == ["write", "work", "approve"], f"{code}: {beats}"
        for theme in ("light", "dark"):
            for shape in ("", "-phone"):
                for beat in (1, 2, 3):
                    name = f"hero-{code}-{theme}{shape}-{beat}.webp"
                    assert f"media/{name})" in page, f"{code}: {name} is not on the page"
                    size = (DIST / "media" / name).stat().st_size
                    assert size < 50_000, f"{name}: {size} bytes — scripts/shoot_hero.py"
    weight = sum(len(gzip.compress(p.read_bytes())) for p in (DIST / "hero").iterdir())
    assert weight < 250_000, f"the scene weighs {weight} bytes, compressed"
    scene = (DIST / "hero/scene.js").read_text(encoding="utf-8")
    assert not re.search(r"['\"]#[0-9a-fA-F]{3,8}['\"]|0x[0-9a-fA-F]{6}|rgba?\(", scene), (
        "a colour is written in the scene rather than read from the tokens"
    )
    three = (DIST / "hero/three.js").read_text(encoding="utf-8")
    version = _searched(r"^/\* three ([\d.]+), MIT", three).group(1)
    assert f"three@{version}" in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")


def test_the_hero_ends_on_what_ponos_works_with_claude_code_alone_required() -> None:
    """Under the first screen, a row of what Ponos works with, each linked.

    The integrations only came at the fifth section. The row names Claude Code
    first, marked required, linked to the install, then the optional ones, each
    linked to its product page (the home no longer explains them); its marks are inline monochrome SVG in
    currentColor — one drawing for light and dark, nothing to fetch — and a
    brand whose mark is in doubt is written as its name only.
    """
    pages = {
        "Claude Code": "#install",
        "GitHub": "product/github/",
        "Telegram": "product/telegram/",
        "Slack": "product/slack/",
        "OpenRouter": "product/openrouter/",
        "Dokploy": "product/dokploy/",
        "Tailscale": "product/tailscale/",
        "Claude · MCP": "product/mcp/",
    }
    for file, required in ((LANDING, "required"), (DIST / "fr/index.html", "requis")):
        page = file.read_text(encoding="utf-8")
        hero = page.split('<section class="hero" id="top">', 1)[1].split("</section>", 1)[0]
        row = hero.split('<div class="wrap works-with">', 1)[1]
        assert hero.index('id="hero-scene"') < hero.index("works-with"), "the row is not under"
        links = re.findall(r'<a href="([^"]+)"[^>]*>(?:<svg[^>]*>.*?</svg>)?([^<]+)</a>', row)
        assert {name: href for href, name in links} == pages, f"{file.name}: {links}"
        assert [name for _, name in links] == list(pages), f"{file.name}: {links}"
        ids = set(re.findall(r'\bid="([^"]+)"', page))
        for href, name in links:
            if href.startswith("#"):
                assert href[1:] in ids, f"{file.name}: {name} links {href}, which is not there"
            else:
                built = file.parent / href / "index.html"
                assert built.is_file(), f"{file.name}: {name} links {href}, which is not built"
        needed = _searched(r'<li class="needed">(.*?)</li>', row).group(1)
        assert "Claude Code" in needed and f'<span class="badge">{required}</span>' in needed
        assert "<img" not in row, "a mark is fetched rather than drawn"
        for svg in re.findall(r"<svg[^>]*>", row):
            assert 'fill="currentColor"' in svg and 'aria-hidden="true"' in svg, svg


def test_the_proof_that_ponos_builds_ponos_comes_before_the_price() -> None:
    """Made by Ponos himself, with a number, before the price rather than after the FAQ.

    The claim at the bottom of the page, in words only, was read by nobody. It
    follows what Ponos does, the same count in both languages, and says when it
    was counted: a number on a public page is one somebody may check.
    """
    counts = []
    for file in (LANDING, DIST / "fr/index.html"):
        page = file.read_text(encoding="utf-8")
        order = re.findall(r'<section\b[^>]*\bid="([^"]+)"', page)
        assert order == ["top", "console", "loop", "tasks", "handmade", "cost", "install"], (
            f"{file.name}: the sections moved: {order}"
        )
        proof = page.split('<section id="handmade"', 1)[1].split("</section>", 1)[0]
        figure = int(
            _searched(r"<div class=\"proof-figure\">\s*<b><data value=\"(\d+)\"", proof).group(1)
        )
        said = re.sub(r"<[^>]+>", "", proof)  # the numbers and the date sit in tags the build fills
        assert re.search(r"(?:Counted on|Compté le) \d{1,2} \w+ 20\d\d", said), (
            f"{file.name}: the count does not say when it was made"
        )
        counts.append(figure)
    assert counts[0] == counts[1], f"the two pages give two counts: {counts}"


def test_the_landing_page_keeps_one_grid_of_cards_and_one_bold_fragment_a_paragraph() -> None:
    """A rhythm rather than five grids of the same cards one after the other.

    Two grids of cards at most — the rest is a film, a band, a screenshot,
    lists without frames — and one bold fragment per paragraph or card: bold in
    every one of them, nothing stands out.
    """
    for file in (LANDING, DIST / "fr/index.html"):
        page = file.read_text(encoding="utf-8")
        body = page.split("<main>", 1)[1].split("</main>", 1)[0]
        grids = re.findall(r'class="grid\b', body)
        assert len(grids) <= 2, f"{file.name}: {len(grids)} grids of cards"
        for block in re.findall(r"<(p|article|li)\b[^>]*>(.*?)</\1>", body, re.S):
            if block[0] == "li" and "<li" in block[1]:
                continue
            bold = re.findall(r"<(?:b|strong)>", block[1])
            assert len(bold) <= 1, f"{file.name}: bold {len(bold)} times in {block[1][:80]!r}"


def test_the_site_serves_the_installer_at_a_short_address() -> None:
    """`curl -LsSf https://the-ponos.app/install | sh`, one line on a phone.

    The raw GitHub address broke over four lines on a phone. GitHub Pages
    redirects nothing, so `docs/install` is a script of three lines that fetches
    the real installer — written once, `install.sh` — and runs it, or nothing
    when the download fails.
    """
    short = (DIST / "install").read_text(encoding="utf-8")
    assert short.startswith("#!/bin/sh\n") and "set -eu" in short
    assert (
        "installer=$(curl -LsSf https://raw.githubusercontent.com/hermez-agency/ponos/main/install.sh)"
        in short
    ), "the short address does not fetch the repository's installer"
    assert 'exec sh -c "$installer"' in short
    for file in (LANDING, DIST / "fr/index.html"):
        page = file.read_text(encoding="utf-8")
        assert "raw.githubusercontent.com" not in page, f"{file.name} still shows the long address"
        assert page.count("<code>curl -LsSf https://the-ponos.app/install | sh</code>") == 1
        # The hero copies it and does not show it: the install section does, once.
        assert (
            '<code id="install-cmd" hidden>curl -LsSf https://the-ponos.app/install | sh</code>'
            in page
        )


def test_the_site_answers_the_icons_a_browser_asks_for_and_a_page_of_its_own_for_a_lost_one() -> (
    None
):
    """`/favicon.ico` and `/apple-touch-icon.png` are asked for whatever the page declares.

    A browser, a feed reader or an iPhone saving the page look for them at the
    root without reading a <link> — a 404 there is a blank square on a home
    screen. And an address that does not exist lands on GitHub Pages' own 404
    unless `docs/404.html` is there to say Ponos.
    """
    import struct

    ico = (DIST / "favicon.ico").read_bytes()
    reserved, kind, count = struct.unpack("<HHH", ico[:6])
    assert (reserved, kind) == (0, 1) and count >= 2, "favicon.ico is not an icon with its sizes"
    sizes = {ico[6 + 16 * n] or 256 for n in range(count)}
    assert {16, 32} <= sizes, f"favicon.ico lacks the tab's sizes: {sizes}"
    touch = (DIST / "apple-touch-icon.png").read_bytes()
    assert touch.startswith(b"\x89PNG") and struct.unpack(">II", touch[16:24]) == (180, 180)
    page = LANDING.read_text(encoding="utf-8")
    assert 'rel="apple-touch-icon" href="apple-touch-icon.png' in page, (
        "the page does not declare its touch icon"
    )
    lost = (DIST / "404.html").read_text(encoding="utf-8")
    assert "Ponos" in lost and 'href="/"' in lost, "the 404 does not lead back to the site"
    assert 'href="/mascot/favicon.svg' in lost, (
        "a 404 at any depth loses its icon with a relative path"
    )
    script = (PONOS / "scripts/mascot.mjs").read_text(encoding="utf-8")
    assert "favicon.ico" in script and "apple-touch-icon.png" in script, (
        "the site's icons are not drawn from the mascot"
    )


def _anchors(page: str) -> set[str]:
    """The anchors GitHub gives a page's headings, and the ones it declares.

    GitHub's rule: lowercase, drop what is neither a letter, a digit, a space, a
    hyphen nor an underscore, and turn spaces into hyphens. Headings inside a
    code block are not headings.
    """
    anchors: set[str] = set()
    fenced = False
    for line in (PONOS / page).read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        heading = re.match(r"#{1,6} (.+)", line)
        if heading:
            text = heading.group(1).strip().lower().replace("`", "")
            anchors.add(re.sub(r"[^\w\- ]", "", text).replace(" ", "-"))
        anchors.update(re.findall(r'<a id="([^"]+)"', line))
    return anchors


def _resolves(page: str, anchor: str) -> bool:
    """Whether `page#anchor` lands on a heading — `readme` is GitHub's own, the top."""
    if not (PONOS / page).is_file():
        return False
    return not anchor or anchor == "readme" or anchor in _anchors(page)


def test_the_site_links_documentation_anchors_that_exist() -> None:
    """A link into the documentation is a promise the documentation keeps.

    The site sends everything it no longer explains to a heading of the guide it
    serves under /docs/ (built from `guide/`), and so do llms.txt, the blog and the
    comparisons (`compare/content/`, whose every row cites the guide as its source) and
    the use cases (`use-cases/content/`, whose guardrails link the guide) and the
    safety page (`safety/content/`, whose every claim links the guide that holds it);
    the Dokploy template still points at the README and the guide on GitHub: a heading
    renamed or moved to another page without its links is a reader landing at
    the top of a very long page — or on GitHub's 404.
    """
    page = LANDING.read_text(encoding="utf-8")
    ids = set(re.findall(r'\bid="([^"]+)"', page))
    for anchor in re.findall(r'href="#([^"]*)"', page):
        assert anchor in ids, f"the site links #{anchor}, which it does not have"
    for target in re.findall(r'href="([^"#:]+)"', page):
        # `?v=` only makes a browser fetch the file again: the file is what has to exist.
        target = target.split("?", 1)[0]
        assert (DIST / target).exists(), f"the site links {target}, which dist/ does not have"
    repository = r"https://github\.com/hermez-agency/ponos(?:/blob/main/([^#\s\")]+))?#([\w-]+)"
    assert re.search(r'href="docs/[\w/-]*#', page), "the site no longer points at the documentation"
    assert not re.findall(
        r"github\.com/hermez-agency/ponos/blob/main/(?:guide/|CONTRIBUTING)", page
    ), "the site sends its reader to GitHub for a page /docs/ serves"
    comparisons = [
        str(path.relative_to(ROOT)) for path in sorted(ROOT.glob("compare/content/*/*.md"))
    ]
    use_cases = [
        str(path.relative_to(ROOT)) for path in sorted(ROOT.glob("use-cases/content/*/*.md"))
    ]
    use_cases += [str(path.relative_to(ROOT)) for path in sorted(ROOT.glob("safety/content/*.md"))]
    for source in ("dist/index.html", "dist/llms.txt", *comparisons):
        for target, anchor in re.findall(repository, (ROOT / source).read_text(encoding="utf-8")):
            assert _resolves(target or "README.md", anchor), (
                f"{source} links {target or 'README.md'}#{anchor}, which has no such heading"
            )
    # The guide served by the site, /docs/ (scripts/build_blog.py): the anchor is checked
    # on the page built, which is what the reader lands on.
    articles = [str(path.relative_to(ROOT)) for path in sorted(ROOT.glob("blog/content/*/*.md"))]
    served = r'(?:https://the-ponos\.app/|"/|"(?:\.\./)?)docs/((?:[\w-]+/)?)#([\w-]+)'
    sources = [
        "dist/index.html", "dist/fr/index.html", "dist/llms.txt", *comparisons, *use_cases, *articles,
    ]  # fmt: skip
    for source in sources:
        for target, anchor in re.findall(served, (ROOT / source).read_text(encoding="utf-8")):
            built = DIST / "docs" / target / "index.html"
            assert built.is_file(), f"{source} links /docs/{target}, which is not built"
            assert f'id="{anchor}"' in built.read_text(encoding="utf-8"), (
                f"{source} links /docs/{target}#{anchor}, which has no such heading"
            )


def test_every_landing_page_answers_the_four_others() -> None:
    """Five languages, each the same page: one canonical, five `hreflang`, five `og:locale`.

    Each page names the four others, as a search engine wants it (reciprocal
    `hreflang`, `x-default` on the English one), each is in the sitemap with the
    same five, and each menu names them all, in their own language. What exists
    in English only is linked one folder up and says so.
    """
    sitemap = (DIST / "sitemap.xml").read_text(encoding="utf-8")
    english_ids = set(re.findall(r'\bid="([^"]+)"', LANDING.read_text(encoding="utf-8")))
    for code, home in common.HOME_LANGS.items():
        path = f"dist/{home.folder}index.html"
        page = (ROOT / path).read_text(encoding="utf-8")
        url = LANDINGS[path]
        assert f'<html lang="{code}">' in page, path
        assert page.count('<link rel="canonical"') == 1, path
        assert f'<link rel="canonical" href="{url}">' in page, path
        assert f'<meta property="og:locale" content="{common.OG_LOCALES[code]}">' in page, path
        assert page.count('property="og:locale:alternate"') == len(common.HOME_LANGS) - 1
        assert 'hreflang="x-default" href="https://the-ponos.app/"' in page, path
        for other, there in common.HOME_LANGS.items():
            target = f"https://the-ponos.app/{there.folder}"
            assert f'<link rel="alternate" hreflang="{other}" href="{target}">' in page, (
                f"{path} does not name its {other} twin"
            )
            if other != code:
                # The menu, the phone's menu and the footer.
                assert page.count(f'hreflang="{other}" lang="{other}">{there.name}</a>') == 3, (
                    f"{path}: {other} is missing from a language menu"
                )
        assert f"<loc>{url}</loc>" in sitemap
        assert set(re.findall(r'\bid="([^"]+)"', page)) == english_ids, (
            f"{path} no longer shares the English page's anchors"
        )
        assert "{{" not in page and "}}" not in page, f"{path}: a sentence left untranslated"
        if code not in common.LANGS:
            for section in ("docs", "blog", "compare", "safety", "use-cases"):
                for found in re.findall(rf'href="\.\./{section}/[^"]*"([^>]*)>', page):
                    assert 'hreflang="en"' in found, f"{path}: ../{section}/ does not say English"
                assert f'href="{section}/' not in page, f"{path} links a {section} it has not"
    entry = re.search(r"<url>\s*<loc>https://the-ponos.app/de/</loc>(.*?)</url>", sitemap, re.S)
    assert entry, "the German home is not in the sitemap"
    for there in common.HOME_LANGS.values():
        assert f'href="https://the-ponos.app/{there.folder}"/>' in entry.group(1)


def test_the_french_landing_page_answers_the_english_one() -> None:
    """`/fr/` is the same page in French, and each says so to the other.

    A visitor who writes French finds a page in their language, and a search
    engine is told which is which: reciprocal `hreflang`, a canonical of its own,
    both in the sitemap, and the signature in the footer. What the page links
    must exist from its own folder, one level down.
    """
    english = LANDING.read_text(encoding="utf-8")
    french_file = DIST / "fr/index.html"
    french = french_file.read_text(encoding="utf-8")
    assert '<html lang="fr">' in french and '<html lang="en">' in english
    assert '<link rel="canonical" href="https://the-ponos.app/fr/">' in french
    for page in (english, french):
        for lang, url in (("en", "https://the-ponos.app/"), ("fr", "https://the-ponos.app/fr/")):
            assert f'<link rel="alternate" hreflang="{lang}" href="{url}">' in page
        assert 'hreflang="x-default" href="https://the-ponos.app/"' in page
    assert 'href="fr/"' in english and 'href="../"' in french, "the language switch is missing"
    assert "A Hermez product" in french and "A Hermez product" in english
    assert "Écris le ticket. <span>Il revient fait.</span>" in french
    sitemap = (DIST / "sitemap.xml").read_text(encoding="utf-8")
    for url in ("https://the-ponos.app/", "https://the-ponos.app/fr/"):
        assert f"<loc>{url}</loc>" in sitemap
    ids = set(re.findall(r'\bid="([^"]+)"', french))
    assert ids == set(re.findall(r'\bid="([^"]+)"', english)), (
        "the two pages no longer share their anchors"
    )
    for anchor in re.findall(r'href="#([^"]*)"', french):
        assert anchor in ids, f"the French page links #{anchor}, which it does not have"
    for target in re.findall(r'(?:href|src|poster)="([^"#:]+)"', french):
        target = target.split("?", 1)[0]
        assert (french_file.parent / target).exists(), f"/fr/ links {target}, which is not there"


def test_the_site_is_drawn_with_brand_assets_tokens_and_no_colour_of_its_own() -> None:
    """One theme, Brand Assets', from its registry: the home names no colour and no face of its own."""
    page = LANDING.read_text(encoding="utf-8")
    assert '<link rel="stylesheet" href="tokens.css">' in page, "the site does not load the tokens"
    tokens = (DIST / "tokens.css").read_text(encoding="utf-8")
    assert tokens.count("@theme") == 1, "the console's copy of the theme is served over the site's"
    assert "--subtype-bug" in tokens, "what Ponos builds on the theme is missing"
    style = page.split("<style>", 1)[1].split("</style>", 1)[0]
    stray = re.findall(r"#[0-9a-fA-F]{3,8}\b", style)
    assert not stray, f"the site names colours of its own: {stray}"
    for gone in ("Inter", "Instrument Serif", "#3b82f6"):
        # A whole word: `IntersectionObserver` is not the old face.
        assert not re.search(rf"(?<!\w){re.escape(gone)}(?!\w)", page), (
            f"{gone} is the old identity"
        )
    assert "@fontsource-variable/space-grotesk" in page, "the site does not load the headings' face"
    assert "Bricolage" not in page, "Bricolage Grotesque is the old headings' face"
    assert "schibsted" not in page.lower(), "Schibsted Grotesk is the old headings' face"
    for gone in ("DM+Sans", "JetBrains+Mono"):
        assert gone not in page, f"{gone} is the old identity"
    assert "ponos-theme" in page and 'kept !== "light"' in page, (
        "the site has no light and dark, dark by default"
    )
    assert "prefers-color-scheme" not in page, "the site follows the system again"
