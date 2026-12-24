"""Les images fixes du hero, tirées de la scène elle-même.

La page s'ouvre sur une image de la scène, qui reste sans WebGL, sans JavaScript ou quand
le visiteur ne veut pas de mouvement. Dessinée à part, elle dirait vite autre chose que la
scène : ce script ouvre donc chaque accueil construit et demande à `public/hero/scene.js`
ses trois poses, dans les deux thèmes, pour l'ordinateur et pour le téléphone, puis les
écrit dans `public/media/hero-<langue>-<thème>[-phone]-<temps>.webp`.

    python3 scripts/build_blog.py --offline && uv run python scripts/shoot_hero.py

À refaire quand la scène, ses mots (`home/`), la mascotte ou les jetons changent.
"""

from __future__ import annotations

import base64
import functools
import http.server
import threading
from typing import Any

from playwright.sync_api import sync_playwright
from website.common import DOCS, HOME_LANGS, PUBLIC

# La taille de chaque image, au rapport du cadre dans `home/index.html` : une fois et demie
# ce qu'un ordinateur affiche, deux fois ce qu'un téléphone affiche.
SHAPES = {"": (1150, 920), "-phone": (780, 640)}
# Les pilotes de la machine s'ils répondent ; Chrome dessine sur le processeur sinon.
CHROME = ("--use-angle=gl-egl", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader")
SHOOT = """
async ({ width, height, phone, dark }) => {
  document.documentElement.classList.toggle('dark', dark);
  const { stills } = await import('/hero/scene.js');
  return stills(document.getElementById('hero-scene'), { width, height, phone });
}
"""


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass


def main() -> None:
    handler = functools.partial(_Quiet, directory=str(DOCS))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as playwright:
        chrome = playwright.chromium.launch(channel="chrome", args=list(CHROME))
        # Mouvement réduit : la page ne lance pas sa propre scène à côté.
        page = chrome.new_page(reduced_motion="reduce")
        for code, home in HOME_LANGS.items():
            page.add_init_script(f"localStorage.setItem('ponos-lang', '{code}')")
            page.goto(f"http://127.0.0.1:{server.server_port}/{home.folder}")
            for theme in ("light", "dark"):
                for shape, (width, height) in SHAPES.items():
                    asked = {
                        "width": width,
                        "height": height,
                        "phone": bool(shape),
                        "dark": theme == "dark",
                    }
                    for beat, url in enumerate(page.evaluate(SHOOT, asked), 1):
                        name = f"hero-{code}-{theme}{shape}-{beat}.webp"
                        (PUBLIC / "media" / name).write_bytes(base64.b64decode(url.split(",")[1]))
        chrome.close()
    server.shutdown()


if __name__ == "__main__":
    main()
