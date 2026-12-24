# AGENTS.md

Le site de Ponos, `the-ponos.app`. `README.md` dit comment le construire et le vérifier,
`CONTRIBUTING.md` comment écrire une page : ne les duplique pas ici.

## La frontière avec Ponos

- **Ici** : `home/`, `blog/`, `compare/`, `use-cases/`, `product/`, `guides/`, `help/`,
  `safety/`, `chat/` (les sources), `public/` (ce qui s'écrit à la main et se sert tel quel) et le
  générateur, `scripts/build_blog.py` et `scripts/website/` — le commun (`common.py`), la
  vitrine (`showcase.py`), la documentation (`documentation.py`) et le changelog
  (`changelog.py`), qui ne se lisent pas entre eux.
- **Chez Ponos** (`hermez-agency/ponos`) : `guide/` et `CONTRIBUTING.md` (la documentation),
  `CHANGELOG.md` et `changelog/`, la mascotte, les jetons propres à la console, les images du guide
  et du README.
- **Entre les deux, une seule porte : `site.toml`**, dans Ponos, qui nomme chaque fichier
  qu'il fournit. `scripts/website/source.py` est seul à le lire, dans le clone que nomme
  `PONOS_SOURCE` (`.ponos-source/` sinon). Le site qui a besoin d'un fichier de plus
  l'ajoute à `site.toml`, chez Ponos, et n'écrit jamais un chemin de Ponos ailleurs.
- Le générateur n'importe pas `ponos`, ni rien hors de la bibliothèque standard, et n'écrit
  pas dans le clone. Ne modifie rien dans `.ponos-source/` : une doc fausse se corrige par
  une PR sur Ponos.

## Règles

- **Aucune page générée n'est commitée.** `dist/` est refait de zéro à chaque build.
- **`public/` et `dist/` sont le site public, pas une documentation interne** : tout fichier
  posé dans `public/` est servi, lié ou non. Audits, notes et plans vont dans `notes/` ; un
  test refuse un `.md` servi et toute entrée de la racine qui n'est pas dans sa liste.
- **L'accueil** (`/`, `/fr/`, `/de/`, `/es/`, `/pt-br/`) est généré depuis un gabarit,
  `home/index.html` (la page anglaise, chaque phrase entre `{{` et `}}`), et un fichier de
  chaînes par langue, `home/<code>.json`, où la phrase anglaise est la clé : une phrase
  changée dans le gabarit fait échouer le build tant qu'une langue ne la porte pas.
- Un article, un comparatif, un cas d'usage, une page produit, un guide ou une question
  d'aide s'ajoute dans les sources, jamais dans `public/`.
- Les couleurs, polices, rayons et ombres sont les jetons de Brand Assets (`tokens.css`) : le
  site n'en nomme aucun à lui. `brand/hermez.css` et `scripts/brand-sync.mjs` sont écrits par
  `node scripts/brand-sync.mjs sync`, jamais à la main ; un écart voulu se déclare, avec sa
  raison, dans `brand-assets.json`, et la CI refuse les autres.
- Les boutons, champs, cartes et la signature « A Hermez product » (en anglais dans toutes les
  langues) sont ceux de Brand Assets recopiés en CSS : le site n'a ni React, ni Base UI, ni Radix.
- Les captures et films de la console se font **depuis Ponos**, qui fait tourner la console :
  `scripts/film-console.mjs`, `shoot-product.mjs`, `shoot-safety.mjs`,
  `shoot-use-cases.mjs`. Leur sortie va dans `public/…/media/`.
- La scène 3D du hero est `public/hero/scene.js` ; ses images fixes en sont tirées par
  `scripts/shoot_hero.py`, à relancer quand la scène, ses mots, la mascotte ou les jetons
  changent. `public/hero/three.js` est généré : ne l'édite pas (CONTRIBUTING.md).
- Un événement Umami s'ajoute à `notes/site-events.md`, et ne se renomme jamais.
- Un lien du site vers la documentation vise `/docs/…`, jamais `blob/main/guide/`.
- Les textes légaux (`blog/legal/`) engagent Hermez : l'agence les relit avant fusion, et la
  source de chaque fait est dans `notes/pages-legales-sources-2026-12.md`.
- **Ne publie rien sur les réseaux** depuis un ticket de ce dépôt : la communication vit
  dans le projet *Communication Hermez*.

## Conventions

- `from __future__ import annotations`, des annotations partout, mypy strict, ruff.
- Les docstrings disent le *pourquoi* d'un choix.
- Messages de commit : une phrase descriptive, en anglais ou en français comme le ticket.
- Aucun fichier propre à un outil d'agent n'est commité (`CLAUDE.md`, `.claude/`).
