#!/usr/bin/env python3
"""Le site entier, des fichiers Markdown aux pages que GitHub Pages sert.

    python3 scripts/build_blog.py            refait dist/ : ce qui est écrit à la main (public/), ce que Ponos fournit tel quel (`site.toml` : mascotte, jetons, images du guide), puis la vitrine (accueil, blog, comparatifs, cas d'usage, produit, guides, aide, sécurité, pages légales), docs/ (depuis les guides de Ponos), le changelog, sitemap.xml et les blocs de llms.txt
    python3 scripts/build_blog.py --offline  le même build sans l'API GitHub : le compte de pull requests commité est gardé
    python3 scripts/build_blog.py --noindex  le même, chaque page HTML fermée aux moteurs : une adresse provisoire

    PONOS_SOURCE=<clone>  le clone de Ponos d'où viennent la documentation, le changelog, la
                          mascotte et les jetons ; sans elle, .ponos-source/

Ce script n'est que l'assemblage. Le générateur est `scripts/website/` : la vitrine
(`showcase.py`), la documentation (`documentation.py`) et le journal des nouveautés
(`changelog.py`), chacun sur `common.py`, et `source.py`, la seule porte vers Ponos.

`dist/` n'est pas commité : le workflow `pages.yml` le construit et le publie, ce qui
reprend du même geste les guides et le CHANGELOG de Ponos tels qu'ils sont ce jour-là.
Il est refait de zéro à chaque fois : une page retirée de ses sources disparaît du site.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from website import changelog, documentation, showcase
from website.common import DOCS, PUBLIC
from website.source import ROOT, copies, published_tokens


def sitemap(entries: list[str]) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )


def _replace_block(text: str, start: str, end: str, block: str) -> str:
    if start in text:
        return re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, text, flags=re.S)
    return text.rstrip("\n") + "\n\n" + block + "\n"


def llms(blocks: list[tuple[str, str, str]]) -> str:
    text = (DOCS / "llms.txt").read_text(encoding="utf-8")
    for start, end, block in blocks:
        text = _replace_block(text, start, end, block)
    return text


def prepare() -> None:
    """`dist/` neuf : les fichiers écrits à la main et ceux de Ponos, que les pages lisent
    (les dimensions d'une capture, `llms.txt`) avant de s'écrire."""
    shutil.rmtree(DOCS, ignore_errors=True)
    shutil.copytree(PUBLIC, DOCS)
    for path, content in copies(DOCS).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def outputs(proof: showcase.Proof) -> dict[Path, bytes]:
    """Chaque page que le build écrit dans `dist/` préparé, et ce qu'il y met."""
    front = showcase.load_showcase()
    guide = documentation.load_guide()
    files = {
        **front.pages(proof),
        **documentation.documentation_pages(guide),
        **changelog.changelog_pages(),
        DOCS / "sitemap.xml": sitemap(
            [
                *front.sitemap(),
                *changelog.changelog_sitemap(),
                *documentation.documentation_sitemap(guide),
            ]
        ),
        DOCS / "llms.txt": llms([*front.llms(proof), documentation.llms_docs(guide)]),
        DOCS / "tokens.css": published_tokens(),
    }
    return {path: text.encode() for path, text in files.items()}


def noindex() -> None:
    """Une adresse provisoire (hermez-agency.github.io) ne doit pas entrer dans un moteur :
    le `robots.txt` d'un sous-dossier n'est pas lu, la balise est donc dans chaque page."""
    for page in DOCS.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        tagged = re.sub(r"<head>", '<head>\n<meta name="robots" content="noindex">', text, count=1)
        page.write_text(tagged, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="ne pas recompter les pull requests sur GitHub : garder le compte commité",
    )
    parser.add_argument(
        "--noindex", action="store_true", help="fermer chaque page HTML aux moteurs de recherche"
    )
    args = parser.parse_args()
    proof = showcase.stored_proof()
    if not args.offline:
        proof = showcase.refreshed_proof(proof)
        showcase.PULL_REQUESTS.write_text(proof.text(), encoding="utf-8")
    prepare()
    files = outputs(proof)
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    if args.noindex:
        noindex()
    print(f"{len(files)} pages écrites dans {DOCS.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
