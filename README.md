# ponos-website

Le site de [Ponos](https://github.com/hermez-agency/ponos), `the-ponos.app` : l'accueil en
cinq langues, le blog, les comparatifs, les cas d'usage, les pages produit, les guides, le
help center, la sécurité, les pages légales, la documentation et le changelog.

> Tant que le domaine n'est pas déclaré sur ce dépôt, `the-ponos.app` est encore servi par
> le dossier `docs/` de Ponos. L'adresse de ce dépôt est provisoire et fermée aux moteurs.

## Construire

Python 3.11+, sans rien installer. La documentation, le changelog, la mascotte et les jetons
de la console viennent d'un clone de Ponos, que nomme son fichier `site.toml` :

```sh
git clone --depth 1 https://github.com/hermez-agency/ponos .ponos-source
python3 scripts/build_blog.py            # écrit dist/
python3 -m http.server -d dist 8000      # http://127.0.0.1:8000
```

`PONOS_SOURCE=<chemin>` prend un autre clone, `--offline` ne demande pas à l'API GitHub le
compte des pull requests.

## Vérifier

```sh
uv sync
uv run ruff check . && uv run ruff format --check . && uv run mypy
uv run pytest                            # construit dist/ puis le lit
python3 scripts/check-links.py           # les liens du site ; --external pour ceux des autres
node scripts/brand-sync.mjs check        # le thème, contre Brand Assets ; `sync` le met à jour
```

Les mesures sur téléphone ouvrent le Chrome de la machine, ou le Chromium de Playwright
(`uv run playwright install chromium`) ; sans aucun des deux elles sont sautées.

## Publier

`dist/` n'est pas commité. `.github/workflows/pages.yml` le construit et le publie à chaque
push sur `main`, à la demande (*Actions › Pages › Run workflow*) et chaque nuit, ce qui
reprend les changements de documentation de Ponos.

Comment écrire une page, un article ou un comparatif : [CONTRIBUTING.md](CONTRIBUTING.md).
Les règles du dépôt : [AGENTS.md](AGENTS.md).

MIT — un produit [Hermez](https://hermez.dev).
