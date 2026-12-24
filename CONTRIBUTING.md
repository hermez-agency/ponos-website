# Écrire pour le site

These pages moved here from the CONTRIBUTING.md of Ponos with the site. The console's scripts they
name (`shoot-*.mjs`, `film-console.mjs`, `demo.py`, `workbench.py`) stay in Ponos, which runs the
console.

## The site's landing page, in five languages

`/`, `/fr/`, `/de/`, `/es/` and `/pt-br/` are built by `scripts/build_blog.py` from one template,
`home/index.html`, and one file of strings per language besides English,
`home/<code>.json` (`fr`, `de`, `es`, `pt-BR`). The template is the English page: every
sentence to translate is written between `{{` and `}}`, and the English sentence is the
key of its translation, as in the console's `french.ts`. `{{=name}}` is a value the build
computes — the address, the `hreflang` of the five pages, `og:locale`, the language menu,
the `mailto:` of *Send me the link*. A sentence the English page says two ways takes a
context the English does not show, `{{(tab) Ideas}}`. The template's links are the English
page's, from the site's root: the build takes them one folder up for the other languages,
and what exists in English only — the documentation, and the blog, the comparisons, the use
cases, the safety page and the legal pages outside English and French — says so with
`hreflang="en"`.

So a sentence changed in the template is a new key, and the build fails, naming the
language and the sentence, until every `home/<code>.json` carries it — as it fails on a
key no sentence uses any more. A test checks that each translation keeps the tags and links of its English
sentence. Edit the template or a strings file, then:

```sh
python3 scripts/build_blog.py
```

The header is not in the template: `site_header`, in the same script, writes it for the
whole site — landing pages (`{{=header}}`) and every other page — so there is one menu, with
pages in it and never an anchor of the home, but for *Install*. Its style and behaviour are
`public/nav.css` and `public/nav.js`, written by hand and loaded everywhere. A product page or
a guide added to the menu needs its name in `home/de.json`, `es.json` and `pt-BR.json`; `en`
and `fr` take theirs from the script and the pages themselves. A test fails if the landing
pages' menu and the inner pages' differ.

### The hero's scene

The hero is one 3D scene, a ticket from the words to the yes: `public/hero/scene.js`, written by
hand, which the page fetches once loaded. It reads the robot's shape, colours and faces from
`mascot/ponos-robot.js`, the page's colours from `tokens.css`, and the words of its cards from the
JSON in the figure, `{{(scene) …}}` in the template. The ticket is the film's: same title, same
number, same cost — change one, change the other.

The picture the page opens on, and keeps without WebGL, without script or under reduced motion, is
shot from the scene. After a change to the scene, its words, the mascot or the tokens:

```sh
python3 scripts/build_blog.py --offline
uv run python scripts/shoot_hero.py      # public/media/hero-<lang>-<theme>[-phone]-<beat>.webp
```

`public/hero/three.js` is Three.js 0.188.0 cut down to what `home/three.js` names, and is never
edited. To build it again, in a folder of its own with `npm install three@0.188.0 esbuild@0.28.2`
and a copy of `home/three.js`:

```sh
npx esbuild three.js --bundle --minify --format=esm --legal-comments=none \
  "--banner:js=/* three 0.188.0, MIT (c) three.js authors - built from home/three.js, never edited: CONTRIBUTING.md */" \
  --outfile=<site>/public/hero/three.js
```

A test holds the two files, compressed, under 250 KB.

A language is one more entry in `HOME_LANGS` (its folder, its name in itself), its
`og:locale` in `OG_LOCALES`, its month names in `MONTHS` and its `home/<code>.json`; the
sitemap, the `hreflang` of every landing page and the language menu follow; its pictures of the
hero come from `scripts/shoot_hero.py`. Visitors
are sent from `/` to their language by `LANGUAGE_SCRIPT` — `pt-BR`, then `pt`, then any
`pt-…` —, and the menu keeps their choice.

---

## The site's blog

Articles are Markdown files in the repository; publishing one is adding a file
and running the build. They live in `blog/content/<lang>/<slug>.md` (`en` and
`fr`) — not under `public/`, which is served as it is and where a test refuses
Markdown. The file name is the slug: `/blog/<slug>/`, `/fr/blog/<slug>/`.

```markdown
---
title: "The title"
description: One or two sentences — the meta description, the Open Graph text and the lead.
date: 2026-11-13
updated: 2026-12-01      # optional
tags: [Claude Code, backlog]
lang: en
translation: slug-of-the-french-version   # optional; one side is enough
category: Behind the scenes               # optional
---

Body in Markdown: `##` and `###` headings (the page's `h1` is the title), lists,
code fences, tables, `> quotes` (end with `> — source` for a citation),
`> [!NOTE] Title` for an aside, and an image alone on its line for a wide figure
(its title is the caption).
```

Every article ends on the same block, written by the build and not by the
article: the install command with its *Copy* button, then *See it in action*
(the landing page's film) and the repository — `_install_block` in
`scripts/build_blog.py`, the one the comparisons and use cases end on, with
their Umami events (`notes/site-events.md`). An article's last section may still
say how to try what it showed, but it does not repeat the install command.

The legal notice and the privacy policy go through the same build:
`blog/legal/<lang>/<slug>.md`, served at `/<slug>/` and `/fr/<slug>/` with the
blog's look, footer and sitemap entry. Their front matter is an article's, without
tags; `date` is the « Updated » date the page shows. Their addresses are fixed in
`LEGAL_PAGES` (`scripts/build_blog.py`), which every footer of the site links —
the landing pages' (`home/index.html`) and the hand-written one of `public/404.html`
included, and a test holds them together. These texts commit Hermez: a change to
them is read by the agency before it is merged, and where each fact comes from
is kept in `notes/pages-legales-sources-2026-12.md`.

The same build recounts the proof — « 721 of the repository's 780 pull requests »,
in the *Made by Ponos himself* section of the landing pages, their
JSON-LD (`interactionStatistic`) and `llms.txt`. A pull request is
Ponos's when its branch starts with `ticket/`, the one the runner opens for a
ticket; the total is every pull request of the repository, open, closed or merged.
The build pages through the GitHub API (`GH_TOKEN` or `GITHUB_TOKEN` when set,
anonymous otherwise), writes both numbers and the day of the count into
`blog/pull-requests.json`, then into each element a `data-pr` attribute marks —
never type a number there by hand. Without the network, or when the API refuses,
it keeps the last count it knows and says so; an unchanged count keeps its date,
and `--offline` does not ask it at all.

### An article's illustration

Every article has an illustration — a flat SVG drawn by Claude to Brand Assets' grammar
and Ponos' palette (no text, no logo, no character; the same grammar as the other Hermez
blogs, only the palette changes). The method, the palettes and the tool live in
[brand-assets](https://github.com/hermez-agency/brand-assets) — its
`skills/illustrations-article/SKILL.md` — and are not copied here. With a clone of it and
`pnpm install` run once in its `site/`:

1. Draw the SVG from `pnpm illustrations template ponos`, check it
   (`pnpm illustrations check`) and look at its rasters in both themes, as the skill says.
   Keep the source in `blog/illustrations/<name>.svg`.
2. Write the rasters next to the pages, with absolute paths:

   ```sh
   pnpm --dir <brand-assets>/site illustrations rasterize <site>/blog/illustrations/<name>.svg \
     --out <site>/public/blog/illustrations --themes light,dark
   ```

   That gives `<name>-480|960.avif|webp` (and `-dark-`) and `<name>-share.jpg`, 1200 × 630.
3. Declare it in `blog/illustrations/illustrations.json`, under `<lang>/<slug>` — one entry
   per article, the English and French versions sharing the file, each with its own `alt`.

The page inlines the SVG, so it follows the site's light/dark switch (an `<img>` would
follow only the system's setting); the index and the "read also" cards serve the rasters
in a `<picture>` (AVIF, then WebP, 480 and 960 wide), one per theme, and `og:image` is the
share JPEG. The build has no Node and does not rasterize: it fails, naming the file, when an
article has no illustration, or when a declared one lacks its SVG or one of its nine rasters.

Then `python3 scripts/build_blog.py` writes the article page, both blog indexes
(newest first, as cards), one Atom feed per language, `sitemap.xml` and the
Blog block of `llms.txt`, all in `dist/`.
Every page gets its canonical, `hreflang` between the two versions, Open Graph and
Twitter Card, and JSON-LD (`BlogPosting`, `BreadcrumbList`; the author and publisher
are Hermez, never a person). The look is Brand Assets' `Article`
(`site/src/ui/article.tsx`) written as plain CSS in `public/blog/blog.css`; a change
to that component is made there first, then copied here.

Every page of the site — the landing page, its French twin, the blog — loads
`public/events.js`, which sends to Umami what the visits alone do not tell: the install
command copied, the film played, a click out to GitHub. The events, their properties and
how to check them locally are listed in [`notes/site-events.md`](notes/site-events.md);
a test keeps that list and the script in step, and a name, once sent, is never renamed.

### The comparisons

`/compare/` and one page per tool (`/compare/<slug>/`, `/fr/compare/<slug>/`) are built by
the same script, from `compare/content/<lang>/<slug>.md` — `index.md` for `/compare/`, and
the same slug in both languages, which is what makes them twins:

```markdown
---
name: Timon                      # the breadcrumb, the cards, the links between pages
title: Ponos vs Timon
description: The lead and the meta description.
verified: 2026-12-16             # the day every fact was checked on the tool's own pages
order: 1                         # its place on the index
---

A short introduction, then `## At a glance`: a table whose last column, on every row,
links where each side was read. Then the arguments, `## When Timon is the best choice`,
`## Sources`, and last `## FAQ`, one `### question` per entry.
```

The page adds the breadcrumb, the verification date, the FAQ as `<details>` and as
`FAQPage` JSON-LD (beside `BreadcrumbList`), the links to the other comparisons, and ends
on the install command. A comparison without a date, a FAQ or its sources does not build,
and `tests/test_blog.py` refuses a row of the table that cites nothing. Nothing goes on a
page that the other tool's own site, documentation or repository does not say: check it
again on the day you change the page, and move `verified`. In a table cell, a literal
`|` is written `\|`.

### The use cases

`/use-cases/` and one page per kind of task (`/use-cases/<slug>/`, `/fr/use-cases/<slug>/`:
`code`, `writing`, `external-action`, `publication`) are built by the same script, from
`use-cases/content/<lang>/<slug>.md` — `index.md` for `/use-cases/`, the same slug in both
languages:

```markdown
---
name: Code                       # the breadcrumb, the cards, the links between pages
title: Turn a ticket into a reviewed pull request with Claude Code
description: The lead and the meta description.
order: 1                         # its place on the index
ticket: Pricing page: add a FAQ under the table   # the ticket as somebody writes it…
type: Code
project: Landing page — acme/landing
mission: Under the pricing table, add a FAQ…
capture: The alt text of the capture.
caption: The line under it.
---

An introduction, then the sections, with a line `{{ticket}}` where the ticket goes and a
line `{{capture}}` where what Ponos brought back goes; `## FAQ` last, if any.
```

The capture is the console itself: `node scripts/shoot-use-cases.mjs` seeds a throwaway
board with one made-up ticket per kind and language (its `TICKETS`, which say the same
mission as the page), opens each ticket's window in headless Chrome, and writes
`public/use-cases/media/<slug>-<lang>-<theme>.webp`. A page without its ticket, its capture
or one of its two pictures does not build. The landing page's four cards link the four
pages.

### The Ponos Chat page

`/chat/` and `/fr/chat/` are built by the same script from `chat/content/<lang>/chat.md`
(frontmatter `title`, `description`, `date`, then the text). Ponos Chat does not exist yet:
the page says so, gives no price nor date, and ends on a waiting list — two Brevo forms and
lists of their own (`CHAT_WAITLIST`), sent by `public/newsletter.js`, with an optional
question (the `PONOS_USER` contact attribute).

### The safety page

`/safety/` and `/fr/safety/` — what protects your code, and your accounts — are built by the
same script, from `safety/content/<lang>.md`: a frontmatter (`name`, the breadcrumb and the
footer link; `title`; `description`), the sections, and `## FAQ` last. Every claim on it is
one the code keeps, and links the guide that says so: a behaviour that changes changes this
page too. Its pictures are lines of their own:

```markdown
{{shot safety/guards | The alt text. | The line under it.}}
```

`safety/guards` is `public/safety/media/guards-<lang>-<theme>.webp`, shot by
`node scripts/shoot-safety.mjs` on a throwaway board (a `[guards]` table, the refusals written
into the journal, the vault's entries sealed with made-up values); `use-cases/code` is the
use case's own picture, when the screen is the same. A picture missing in one language or
theme stops the build. The step where you decide and the footer of the landing
pages link the page, and so does the footer of every page the script builds.

### The help page

`/help/` and `/fr/help/` — why a star or a share matters to an open-source project, then a few
one-minute gestures — are built by the same script, from `help/content/<lang>.md`: a
frontmatter (`name`, the breadcrumb and the footer link; `title`; `description`), a few
paragraphs, then four to six gestures in a row. A gesture is a `### Title {#id}` heading, its
text, and a last line that is a link alone, which becomes its button (one that leads to `#share`
opens the phone's share sheet, or copies the address). The ids are the same in both languages:
they are the `gesture` of the `help-gesture` event and the keys of what the visitor ticked,
kept in their browser (`ponos-help` in localStorage) and never sent. The page asks for a hand
and promises nothing in return. Every page's header has *Star* beside *Docs* (`star`), its
footer *Help Ponos*, and an article leads there under its install block (`help-open`).

### The product pages, the guides, the help center and the changelog

Four more sections, built by the same script, in English and French:

- `/product/` and `/product/<slug>/` — one page per feature (the board, a ticket, the live
  sessions, review and merge, the recurrences, the conversations, the « On » prompt, each
  integration, MCP, the CLI, the desktop app, the phone), from
  `product/content/<lang>/<slug>.md`;
- `/guides/` and `/guides/<slug>/` — step-by-step guides, from `guides/content/<lang>/<slug>.md`;
- `/help/questions/` and `/help/<slug>/` — the help center, one question per page, from
  `help/questions/<lang>/<slug>.md` (`/help/` itself stays the *Help Ponos* page);
- `/changelog/` — the released versions of `CHANGELOG.md`, `Unreleased` left out.

A page is a frontmatter — `name` (menus, cards, breadcrumb), `title`, `description`,
`order` — then Markdown, `## FAQ` last if any; `index.md` is the section's index, whose cards
the build adds. The same slug in both languages makes one page with its `hreflang`. Pictures
are lines of their own:

```markdown
{{shot product/board | The alt text. | The line under it.}}
{{film flow | The alt text of what moves. | The line under it.}}
```

A product page's frontmatter also says its `group` (`steer`, `automate`, `connect` or
`anywhere`: the titles of the index and of the *Product* menu), a `card` (the short line under
its name) and, for an integration, a `logo` (`product/logos/<logo>.svg`, or `ponos` for the
mascot). `order` ranks the pages across the groups. The index opens on those cards, under the
one sentence of its `lead`; its film and text come below. A page without a `logo` shows the
detail of the console `card-<slug>` (`CARDS` in `shoot-product.mjs`): a new feature needs one.

A product page shows at least three screens and one film, a guide at least one picture —
fewer and the build stops, as it does on a picture missing in one language or theme. The
help pages carry `FAQPage` JSON-LD, the others `TechArticle`; all are in `sitemap.xml` with
their `hreflang` and in the Product block of `llms.txt`. The changelog's pictures are named in
`changelog/highlights.json`: an entry's version, a few words of its text (`match`), and the
picture in each language — a match that finds nothing stops the build. Since `/changelog/`
is built from the `CHANGELOG.md` of Ponos, a release reaches the site with its next build,
nightly or by hand (`pages.yml`). The use cases and the
comparisons take the same `{{shot product/…}}` lines.

Every picture is the console itself, on a demonstration board: `node scripts/shoot-product.mjs`
starts a throwaway `ponos service run` (the board of `scripts/demo.py`, a stand-in `claude`
that writes and works through the real API, `gh` and `systemctl` from `scripts/workbench.py`),
opens each screen in headless Chrome over the DevTools protocol — one Chrome per language,
the console's own French — and writes `public/product/media/<shot>-<lang>-<theme>.webp`
(1280×800, a phone 390×844). Its films are screencasts of the same console while the stand-in
works — a ticket from *New ticket* to *Validated*, a session's steps, a conversation that
writes a ticket, the recurrences, the settings, the phone — encoded by `ffmpeg` into
`<film>-<lang>-<theme>.mp4` (H.264, played muted when in view), a `.gif` for where a video
does not play, and a `-poster.webp`. The two terminal films replay the real output of
`install.sh`, run from a local clone into a scratch `HOME`, and of the CLI on the demo board.
Nothing on them is the machine's: the pages' text is checked for the user's name and home
before each picture, and paths are written `~/…`. `--only board,flow`, `--lang fr`,
`--theme dark`, `--no-films` and `--no-terminal` shoot part of it; `--look` writes into the
throwaway directory instead of the site's, `--keep` leaves it; `SHOOT_DEBUG=<dir>` saves the screen after each
click. It needs Node, Google Chrome and `ffmpeg`, and the console's build in
`src/ponos/web/static`.

### The documentation on the site

`/docs/` is the guide itself: one page per file of `guide/` — in the order and under the
names of `guide/README.md`'s summary, which becomes `/docs/` — and Ponos's `CONTRIBUTING.md` as
`/docs/contributing/`. The same script builds them, so a change to a guide is a change to
its page at the site's next build (`pages.yml`: nightly, or by hand). Nothing is copied by
hand, and nothing is written for the site only.

The anchors are GitHub's — `guide/tickets.md#the-statuses` is
`/docs/tickets/#the-statuses` —, a link between guides lands on the site's page, an image
under the `docs/` of Ponos is served from the site's root, and any other file of the repository stays
a link to GitHub. Each page has a sidebar (the pages, and the headings of the one open),
an *Edit on GitHub* link, its canonical, `hreflang` (English only, said in French on the
page), `BreadcrumbList` and `TechArticle` JSON-LD, its place in `sitemap.xml` and in the
Docs block of `llms.txt`. The search is `public/docs/search.js`, by hand: on the first word
typed it fetches the `search.json` the build writes beside each page — its headings and
their text — so two branches touching two guides never touch the same file. The guide's
Markdown is GitHub's (nested lists, code inside a list, raw HTML), rendered by
`GuideMarkdown`, not by the articles' `markdown()`; the look is `.docs-*` and `.guide` in
`public/blog/blog.css`. The site links the documentation at `/docs/…`, never at
`blob/main/guide/` — a test refuses it on the landing pages.

