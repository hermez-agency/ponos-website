# Pages légales du site — d'où vient chaque donnée (PON-774, 16/12/2026)

Les mentions légales et la politique de confidentialité de the-ponos.app
(`blog/legal/`) engagent Hermez. Cette note dit, phrase par phrase, ce qui a été
vérifié et ce qui attend la relecture de Salvador avant la fusion.

## Repris de hermez.dev (relevé le 16/12/2026)

- <https://hermez.dev/mentions-legales> (« Mise à jour le 16 octobre 2026 ») :
  « Le site hermez.dev est édité par l'agence Hermez, agence digitale basée à
  Lyon (France). Contact : contact@hermez.dev. Directeur de la publication :
  Salvador Cardona. » et « hébergé sur un serveur privé virtuel de Hostinger
  International Ltd, 61 Lordou Vironos Street, 6023 Larnaca, Chypre —
  www.hostinger.fr ».
- <https://hermez.dev/confidentialite> : responsable du traitement « L'agence
  Hermez, à Lyon », Umami « hébergé par l'agence », « ne dépose aucun cookie »,
  droits par contact@hermez.dev, réponse sous un mois, réclamation à la CNIL.

hermez.dev ne donne **ni forme juridique, ni adresse postale, ni
immatriculation (SIREN/RCS)** : elles manquent donc aussi ici, et sont demandées
à Salvador plutôt qu'inventées.

## Vérifié directement

- `the-ponos.app` résout vers 185.199.108–111.153 et répond `server: GitHub.com`
  (GitHub Pages, `docs/CNAME`).
- `umami.cardona.digital` et `hermez.dev` résolvent tous deux vers
  148.230.109.72, dont le reverse DNS est `srv1914588.hstgr.cloud` (Hostinger) :
  Umami tourne sur le même VPS Hostinger que hermez.dev.
- Le script `https://umami.cardona.digital/nx.js` (4,7 Ko) : envoie hostname,
  URL, referrer, titre, taille d'écran et langue ; ne lit ni n'écrit aucun
  cookie ; `localStorage` n'y est que lu (désactivation `umami.disabled`) ; la
  réponse HTTP ne pose pas de `Set-Cookie`. La balise du site n'a pas
  `data-do-not-track` : la politique ne promet donc pas le respect de DNT.
- Les bundles de l'interface d'Umami portent la version `3.3.1`.
- Ce que `docs/events.js` ajoute : les événements de `notes/site-events.md`,
  dont les propriétés ne sont que des mots du site.
- Le site charge sa police depuis `cdn.jsdelivr.net` ; la vidéo est servie par
  le site lui-même (`docs/media/`).
- Ponos (`src/ponos/`) : aucune télémétrie, aucune requête vers un domaine
  Hermez. Hôtes contactés : api.anthropic.com, openrouter.ai, api.github.com /
  github.com, api.telegram.org, slack.com, huggingface.co (voix Piper, à la
  demande) et le service push du navigateur. `the-ponos.app` n'y figure que
  comme identifiant (site de la GitHub App, sujet VAPID, icône du MCP).

## À confirmer par Salvador avant la fusion

1. Forme juridique, adresse postale et immatriculation de l'éditeur (ou, si
   Hermez est l'entreprise individuelle de Salvador : nom, adresse, SIRET).
2. La configuration de l'instance Umami, que rien dans ce dépôt ne montre :
   - aucune durée de conservation réglée (la politique dit « pas de durée
     programmée ») ;
   - l'adresse IP non stockée, seule une empreinte salée chaque mois étant
     gardée : c'est le comportement documenté d'Umami, pas une vérification de
     l'instance ;
   - aucun autre site ni partage de données configuré sur cette instance qui
     contredirait « ni cédées, ni croisées ».

## Liste d'attente de Ponos Chat (PON-847, 22/12/2026)

La section « Liste d'attente de Ponos Chat » / « Ponos Chat waiting list », et ce que le
résumé, la mesure d'audience et les droits en disent.

| Ce que dit la politique | D'où cela vient |
| --- | --- |
| Un formulaire et une liste distincts de la newsletter | `CHAT_WAITLIST` dans `scripts/website/showcase.py`, sans adresse commune avec `NEWSLETTER` (un test le garde). Les deux formulaires, relus en ligne le 22/12/2026, s'appellent « Ponos Chat — Waitlist (EN) » et « Ponos Chat — Liste d'attente (FR) ». La liste où chacun range l'adresse se règle dans Brevo : pas relue ce jour-là. |
| L'adresse, et la réponse facultative « Utilises-tu déjà Ponos ? » | Les champs `EMAIL` et `PONOS_USER` (1 : oui, 2 : non) du formulaire de `/chat/`, présents aussi dans ceux de Brevo ; aucune réponse n'est cochée d'avance. |
| Umami compte si l'inscription a abouti, jamais l'adresse ni la réponse | `public/newsletter.js` : `chat-waitlist-signup` ne porte que `result` ; vérifié dans Chrome, réponse de Brevo simulée. |
| Double confirmation, dates d'inscription et de confirmation | Réglage du formulaire dans Brevo, noté dans le commentaire de `CHAT_WAITLIST` à sa création ; à relire dans Brevo (ci-dessous). |
| Ouvertures et clics enregistrés pour chaque e-mail | Repris de la section « Newsletter », même compte Brevo ; pas vérifié à part pour cette liste. |
| Brevo détient la liste | Les formulaires sont servis par `sibforms.com`, le domaine de formulaires de Brevo ; le reste renvoie à la section « Newsletter ». |
| 24 mois au plus | **Aucune source : une proposition de rédaction**, que rien n'applique, ni ce dépôt ni un réglage connu de Brevo. |

À confirmer par Salvador avant la fusion :

1. La durée : garder 24 mois au plus, ou en choisir une autre, dans les deux langues. La
   promesse demande un geste : effacer de Brevo les inscrits de plus de 24 mois, et toute la
   liste une fois l'ouverture annoncée ou le projet abandonné. Personne n'en est chargé.
2. Dans Brevo, pour les deux formulaires : la double confirmation activée, la bonne liste
   au bout, et le suivi des ouvertures et des clics tel que la politique le décrit.
