"""The site's home on a phone, measured in a browser rather than read in its CSS.

What a thumb meets cannot be read off the stylesheet: a link's height is its
line-height, its padding and its font together, and a rule further down wins.
So the two homes are opened in Playwright's Chromium at 375 × 812 — the
audit's phone — and every link and button there is measured where it lands:
44 × 44 at least, 8 pixels from the next one, nothing wider than the screen,
and no text that is read under 14 pixels.

A link inside a sentence is not a target of its own (WCAG 2.5.8 exempts it
too): its height is the line's, and the sentence is what the eye follows.
Everything else — the nav, the menu, the buttons, the lists of links, the
footer — is measured. The cases need Playwright and its Chromium,
or the machine's Chrome (`browser()`); without either they say why they are skipped.
Nothing leaves the machine: the page is served from `dist/` on a loopback
port, and every request elsewhere — the font, Umami — is refused.
"""

from __future__ import annotations

import functools
import http.server
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
from paths import DIST

WIDTH, HEIGHT = 375, 812
TARGET = 44
GAP = 8
TEXT = 14

# What is not text to read, though it is written: the fake window's address
# bar around the filmed console, and what is hidden from a screen reader as
# decoration (the robot's states under the film, the "Works with" label that
# the list's own name says).
NOT_READ = ".window-bar, [aria-hidden='true']"

MEASURE = """
([scope, notRead, TARGET, GAP, TEXT]) => {
  const W = document.documentElement.clientWidth;
  const root = document.querySelector(scope);
  const name = (el) => {
    const text = (el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\\s+/g, ' ');
    return `${el.tagName.toLowerCase()} "${text.slice(0, 40)}"`;
  };
  const shown = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    // A closed <details> keeps its content laid out, but skipped: not shown.
    return el.checkVisibility({ visibilityProperty: true, opacityProperty: true });
  };
  // A link in a sentence: its block holds words of its own, outside any link.
  const inSentence = (el) => {
    if (el.tagName !== 'A' || getComputedStyle(el).display !== 'inline') return false;
    let block = el.parentElement;
    while (block && getComputedStyle(block).display === 'inline') block = block.parentElement;
    const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
    for (let t = walker.nextNode(); t; t = walker.nextNode()) {
      if (t.textContent.trim() && !t.parentElement.closest('a, button')) return true;
    }
    return false;
  };
  const targets = [...root.querySelectorAll('a[href], button, summary, input, select, textarea, [role="tab"]')]
    .filter((el) => shown(el) && !inSentence(el));
  const boxes = targets.map((el) => [el, el.getBoundingClientRect()]);
  const small = boxes
    .filter(([, r]) => r.width < TARGET - 0.5 || r.height < TARGET - 0.5)
    .map(([el, r]) => `${name(el)} ${Math.round(r.width)}×${Math.round(r.height)}`);
  const close = [];
  for (let i = 0; i < boxes.length; i++) {
    for (let j = i + 1; j < boxes.length; j++) {
      const [a, ra] = boxes[i], [b, rb] = boxes[j];
      if (a.contains(b) || b.contains(a)) continue;
      const dx = Math.max(0, rb.left - ra.right, ra.left - rb.right);
      const dy = Math.max(0, rb.top - ra.bottom, ra.top - rb.bottom);
      const gap = Math.max(dx, dy);
      if (gap < GAP - 0.5) close.push(`${name(a)} / ${name(b)} ${gap.toFixed(1)} px`);
    }
  }
  // Wider than the screen: an element that reaches past it, with no box of
  // its own between it and the page to clip or scroll it.
  const wide = [];
  if (document.documentElement.scrollWidth > W) wide.push(`the page, ${document.documentElement.scrollWidth} px`);
  for (const el of root.querySelectorAll('*')) {
    if (!shown(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right <= W + 0.5 && r.left >= -0.5) continue;
    let held = false;
    for (let n = el.parentElement; n && n !== document.body; n = n.parentElement) {
      if (getComputedStyle(n).overflowX !== 'visible') { held = true; break; }
    }
    if (!held) wide.push(`${name(el)} ${Math.round(r.left)}→${Math.round(r.right)}`);
  }
  const tiny = new Set();
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    const el = t.parentElement;
    if (!t.textContent.trim() || el.closest(notRead) || el.closest('script, style, .sr-only') || !shown(el)) continue;
    const size = parseFloat(getComputedStyle(el).fontSize);
    if (size < TEXT - 0.25) tiny.add(`${name(el)} ${size} px`);
  }
  return { targets: targets.length, small, close, wide, tiny: [...tiny] };
}
"""


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass


class _Server(http.server.ThreadingHTTPServer):
    def handle_error(self, request: Any, client_address: Any) -> None:
        pass  # a film the browser stops fetching halfway: not the page's fault


def launch(playwright: Any, **options: Any) -> Any:
    """Playwright's Chromium, or else the machine's Chrome: a CI runner has one already,
    and downloading a second browser is half the time of the run."""
    from playwright.sync_api import Error

    try:
        return playwright.chromium.launch(channel="chrome", **options)
    except Error:
        try:
            return playwright.chromium.launch(**options)
        except Error as error:
            pytest.skip(f"no browser to open the site in: {error.message.splitlines()[0]}")


@contextmanager
def _served() -> Iterator[str]:
    """`dist/` on a loopback port, as Pages serves it."""
    handler = functools.partial(_Quiet, directory=str(DIST))
    server = _Server(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def measure(path: str) -> dict[str, dict[str, Any]]:
    """What the phone meets on `path`: the page, every answer of the FAQ open, then the menu."""
    from playwright.sync_api import Route, sync_playwright

    def local_only(route: Route) -> None:
        if route.request.url.startswith(origin):
            route.continue_()
        else:
            route.abort()

    with _served() as origin, sync_playwright() as playwright:
        chromium = launch(playwright)
        try:
            page = chromium.new_page(
                viewport={"width": WIDTH, "height": HEIGHT},
                device_scale_factor=2,
                is_mobile=True,
                has_touch=True,
            )
            page.route("**/*", local_only)
            page.add_init_script("try { localStorage.setItem('ponos-lang', 'en') } catch (e) {}")
            page.goto(f"{origin}/{path}", wait_until="load")
            page.evaluate(
                "document.querySelectorAll('details:not(#nav-menu)').forEach((d) => { d.open = true })"
            )
            found = {"page": page.evaluate(MEASURE, ["body", NOT_READ, TARGET, GAP, TEXT])}
            page.evaluate("window.scrollTo(0, 0)")
            page.click("#nav-menu-button")
            page.wait_for_selector("#nav-menu-panel", state="visible")
            found["menu"] = page.evaluate(MEASURE, ["header.nav", NOT_READ, TARGET, GAP, TEXT])
            return found
        finally:
            chromium.close()


def _assert_fits(path: str) -> None:
    found = measure(path)
    for where, seen in found.items():
        assert seen["targets"], f"{path}, {where}: no target measured"
        for kind, what in (
            ("small", f"under {TARGET} × {TARGET} px"),
            ("close", f"closer than {GAP} px"),
            ("wide", "wider than the screen"),
            ("tiny", f"text under {TEXT} px"),
        ):
            assert not seen[kind], f"{path}, {where}, {what}:\n  " + "\n  ".join(seen[kind])


def test_the_english_home_fits_a_thumb_on_a_phone() -> None:
    _assert_fits("index.html")


def test_the_french_home_fits_a_thumb_on_a_phone() -> None:
    _assert_fits("fr/index.html")


def test_the_german_home_fits_a_thumb_on_a_phone() -> None:
    _assert_fits("de/index.html")


def test_the_spanish_home_fits_a_thumb_on_a_phone() -> None:
    _assert_fits("es/index.html")


def test_the_brazilian_home_fits_a_thumb_on_a_phone() -> None:
    _assert_fits("pt-br/index.html")


OVERFLOW = """
() => {
  const row = document.querySelector('header.nav .nav-in');
  const out = [...row.querySelectorAll('a, button, summary')]
    .filter((el) => el.checkVisibility() && el.getBoundingClientRect().right > row.getBoundingClientRect().right + 0.5)
    .map((el) => el.textContent.trim() || el.getAttribute('aria-label'));
  if (row.scrollWidth > row.clientWidth) out.push(`the row, ${row.scrollWidth} px in ${row.clientWidth}`);
  return out;
}
"""


def test_the_menu_never_reaches_past_the_screen() -> None:
    """The header of every landing, and of an inner page, from the phone to the wide screen,
    in both themes: it folds into its button before a row runs out of room."""
    from playwright.sync_api import sync_playwright

    pages = ["", "fr/", "de/", "es/", "pt-br/", "compare/", "fr/compare/"]
    found: list[str] = []
    with _served() as origin, sync_playwright() as playwright:
        chromium = launch(playwright)
        try:
            for theme in ("light", "dark"):
                context = chromium.new_context()
                context.route(
                    "**/*",
                    lambda route: (
                        route.continue_() if route.request.url.startswith(origin) else route.abort()
                    ),
                )
                context.add_init_script(
                    f"try {{ localStorage.setItem('ponos-theme', '{theme}');"
                    " localStorage.setItem('ponos-lang', 'en') } catch (e) {}"
                )
                page = context.new_page()
                for path in pages:
                    page.goto(f"{origin}/{path}", wait_until="load")
                    for width in (320, 375, 1001, 1024, 1280, 1440, 1920):
                        page.set_viewport_size({"width": width, "height": HEIGHT})
                        if past := page.evaluate(OVERFLOW):
                            found.append(f"/{path} at {width}, {theme}: {past}")
                context.close()
        finally:
            chromium.close()
    assert not found, "\n".join(found)


def landing_for(languages: list[str], kept: str | None = None) -> str:
    """Where `/` leaves a browser that asks for `languages` — or whose visitor chose `kept`."""
    from playwright.sync_api import sync_playwright

    with _served() as origin, sync_playwright() as playwright:
        chromium = launch(playwright, args=[f"--lang={languages[0]}"])
        try:
            context = chromium.new_context(
                locale=languages[0], extra_http_headers={"Accept-Language": ",".join(languages)}
            )
            page = context.new_page()
            page.route(
                "**/*",
                lambda route: (
                    route.continue_() if route.request.url.startswith(origin) else route.abort()
                ),
            )
            page.add_init_script(
                f"Object.defineProperty(navigator, 'languages', {{ get: () => {languages!r} }})"
            )
            if kept:
                page.add_init_script(
                    f"try {{ localStorage.setItem('ponos-lang', '{kept}') }} catch (e) {{}}"
                )
            page.goto(f"{origin}/", wait_until="load")
            page.wait_for_load_state("load")
            return str(page.url)[len(origin) :]
        finally:
            chromium.close()


def test_the_root_sends_each_browser_to_its_language_and_keeps_the_visitors_choice() -> None:
    """A German browser lands on /de/, a Portuguese one — from Portugal too — on /pt-br/.

    An English one, or one in a language the site does not speak, stays on `/`;
    and a language picked in the menu wins over the browser's.
    """
    assert landing_for(["de-AT", "en"]) == "/de/"
    assert landing_for(["pt-PT"]) == "/pt-br/"
    assert landing_for(["pt-BR", "en"]) == "/pt-br/"
    assert landing_for(["es-MX"]) == "/es/"
    assert landing_for(["en-GB", "de"]) == "/"
    assert landing_for(["ja", "it"]) == "/"
    assert landing_for(["de"], kept="pt-BR") == "/pt-br/"
    assert landing_for(["de"], kept="en") == "/"


@contextmanager
def _hero(*args: str, **context: Any) -> Iterator[Any]:
    """The English home, opened, with Umami's calls kept in `window.sent`."""
    from playwright.sync_api import sync_playwright

    with _served() as origin, sync_playwright() as playwright:
        chromium = launch(playwright, args=list(args))
        try:
            page = chromium.new_context(**context).new_page()
            page.route(
                "**/*",
                lambda route: (
                    route.continue_() if route.request.url.startswith(origin) else route.abort()
                ),
            )
            page.add_init_script(
                "localStorage.setItem('ponos-lang', 'en'); window.sent = [];"
                " window.umami = { track: (name, data) => window.sent.push([name, data]) }"
            )
            page.goto(f"{origin}/", wait_until="load")
            yield page
        finally:
            chromium.close()


PICTURE = """() => getComputedStyle(document.querySelector('.still')).backgroundImage
  .match(/hero-en-[a-z-]+-(\\d)\\.webp/)[1]"""


def _picture(page: Any) -> str:
    return str(page.evaluate(PICTURE))


def test_the_heros_labels_change_its_picture_without_the_scene() -> None:
    """Without WebGL, without script, or when motion is unwelcome: three pictures, three labels."""
    asked: dict[str, dict[str, Any]] = {
        "no WebGL": {},
        "reduced motion": {"reduced_motion": "reduce"},
        "no script": {"java_script_enabled": False},
    }
    for case, context in asked.items():
        args = ("--disable-gpu", "--disable-3d-apis") if case == "no WebGL" else ()
        with _hero(*args, **context) as page:
            page.wait_for_timeout(300)
            assert page.locator(".hero-scene.live").count() == 0, f"{case}: the scene runs"
            assert page.locator(".beats button").is_hidden(), f"{case}: a pause with nothing to"
            read = case != "no script"  # the test's own script is refused with the page's
            if read:
                assert _picture(page) == "1", case
            page.get_by_text("Ponos works", exact=True).click()
            assert page.locator("[value=work]").is_checked(), case
            page.keyboard.press("ArrowRight")
            assert page.locator("[value=approve]").is_checked(), case
            if read:
                assert _picture(page) == "3", case
                sent = page.evaluate("window.sent")
                assert sent == [["hero-step", {"to": "work"}], ["hero-step", {"to": "approve"}]]


def test_the_heros_scene_plays_waits_and_is_led_by_hand() -> None:
    """The film of three beats: it goes on by itself, stops for a hand, and pauses.

    It needs a graphics card, which the scene asks for: without one it keeps its pictures,
    which the test above holds, and this one is skipped.
    """
    from playwright.sync_api import TimeoutError as Late

    at = "parseFloat(document.getElementById('hero-scene').style.getPropertyValue('--at'))"
    with _hero("--use-angle=gl-egl", "--ignore-gpu-blocklist") as page:
        try:
            page.wait_for_selector(".hero-scene.live", timeout=5000)
        except Late:
            pytest.skip("no graphics card to draw the scene")
        assert page.evaluate("document.querySelector('.still').hidden")
        toggle = page.locator(".beats button")
        assert toggle.get_attribute("aria-label") == "Pause the scene"
        before = page.evaluate(at)
        page.wait_for_function(f"{at} > {before} + 0.05")
        toggle.click()
        page.wait_for_timeout(100)
        held = page.evaluate(at)
        page.wait_for_timeout(300)
        assert page.evaluate(at) == held, "paused, the scene goes on"
        assert toggle.get_attribute("aria-label") == "Play the scene"
        toggle.press("ArrowRight")
        assert page.locator("[value=work]").is_checked(), "the arrows do not lead the scene"
        assert page.evaluate("window.sent") == [["hero-step", {"to": "work"}]]
        page.wait_for_timeout(1500)
        assert page.locator("[value=work]").is_checked(), "the beat asked for is not kept"
        page.set_viewport_size({"width": 1024, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth") == 1024, "the scene is wide"
        toggle.click()
        page.wait_for_selector(".hero-scene.playing")
        page.click("#theme-toggle")
        assert page.locator(".hero-scene.live").count() == 1
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_selector(".hero-scene:not(.live) .still", state="visible")
