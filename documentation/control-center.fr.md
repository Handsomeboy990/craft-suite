# Control Center

[English version](control-center.md)

Un tableau de bord local et facultatif pour la suite. Il lit les données de
session, les skills, les agents et la configuration déjà présents sur la
machine, et les présente autour de quatre décisions : où sont allés les
tokens, quels modèles ont servi le travail, comment l'installation se compare
au repository, et ce que chaque projet a coûté.

Il est facultatif. Chaque skill fonctionne sans lui, et rien dans
l'installation, la configuration ou l'usage d'un skill n'en dépend.

## Contraintes de conception

Le principe du repository est de n'avoir aucune dépendance : du Markdown et du
shell. Le Control Center s'y tient.

- Aucune dépendance. La bibliothèque standard de Python 3 et un seul fichier
  HTML. Pas de `pip install`, pas de `npm install`, pas d'étape de build, pas
  de lockfile, pas de `node_modules`.
- Local d'abord. Le serveur écoute uniquement sur `127.0.0.1`, jamais sur une
  interface publique. Il n'ouvre aucune connexion sortante.
- Honnête. Chaque chiffre est lu dans des fichiers locaux. Les comptes de
  tokens sont les chiffres d'usage réels enregistrés dans les transcripts. Une
  mesure qui ne peut pas être établie est affichée comme indisponible, jamais
  inventée.

## Le lancer

```bash
bash install.sh --control-center
```

Il cherche un port libre dans une plage dédiée qui commence à 7317, choisie
pour éviter les ports de développement courants (3000, 5173, 8000, 8080 et
autres), affiche l'URL et ouvre le navigateur. On l'arrête avec Ctrl-C.

```bash
bash install.sh --control-center --no-browser     # sans ouvrir de navigateur
bash install.sh --control-center --port 7400       # demander un port précis
```

Un port n'est jamais supposé libre : la liaison est tentée, et le port libre
suivant de la plage est pris si le premier est occupé.

## Le rapport en terminal

Les mêmes chiffres, sans navigateur :

```bash
bash install.sh --report                  # un résumé texte
python3 control-center/reader.py --json   # toutes les données en JSON
```

## Écrans

| Écran | Rôle |
|---|---|
| Consommation | réduire la consommation : tokens par type, part des subagents, travail par jour, par projet et par agent, constats classés par tokens en jeu avec leur action, sessions les plus lourdes |
| Modèles | choisir les modèles : modèles réels par session et par agent, conformité des tiers selon `agent-tiers.md`, travail par dispatch d'un même agent sur chaque modèle |
| Suite | nettoyer la suite : installation comparée au repository, inventaire avec provenance, état et usage, ce qui n'a pas servi depuis 90 jours, et les comptes de l'apprentissage des sessions : incidents non revus, qui était aux commandes, mesures par semaine, règles à revoir |
| Projets | suivre les projets : dernier travail, sessions, jours actifs, travail, part des agents, jours et constats d'un projet |
| Sources et confidentialité | d'où vient chaque chiffre, les mesures, et la déclaration de confidentialité |

## Le compte des tokens

La consommation est comptée en tokens, jamais en monnaie : aucune table de
prix n'est lue ni conservée. Pour chaque période proposée, les 7, 30 et 90
derniers jours et tout l'historique, le lecteur donne les quatre types de
tokens et les tokens de travail au total, par projet, par modèle, par agent et
par jour, chacun avec sa part du travail ; la part des subagents ; et les
sessions les plus lourdes terminées dans la période. Le rapport en terminal en
affiche les 30 derniers jours.

Les tokens de travail, entrée fraîche plus sortie, classent tout. Écritures et
lectures du cache sont affichées à côté et jamais ajoutées, pour qu'une longue
session ne passe pas en tête simplement parce qu'elle relit son propre cache.
Chaque ventilation fait la somme exacte des totaux de la période. Un
enregistrement sans date ne compte que dans tout l'historique, et le nombre de
ces messages est affiché. Le détail est dans `control-center/README.md` ; la
refonte que ces chiffres servent est la phase 13 de `docs/ROADMAP.md`.

## Le conseiller d'optimisation des tokens

Le conseiller transforme les données réelles des sessions en pistes concrètes,
fondées sur des preuves, pour réduire la consommation de tokens. C'est un
module séparé et pur (`advisor.py`), testable isolément, qui ne contient aucun
texte destiné à l'utilisateur.

Il n'invente jamais un constat. Chaque constat repose sur des comptes présents
dans les transcripts, chaque détection a un seuil documenté en dessous duquel
rien n'est signalé, et une session sans signal suffisant ne produit aucun
constat. Les constats décrivent ce qui a été observé et ce qui pourrait
réduire la répétition ; ils n'affirment jamais qu'un motif a causé un
gaspillage.

Il n'y a plus de score : un nombre sur 100 cachait où allaient les tokens.
Chaque constat porte ce qui est en jeu, en tokens, avec sa mesure et sa base :

| Mesure | Base | Pour |
|---|---|---|
| tokens de sortie des grosses générations | mesurée | sorties volumineuses |
| tokens écrits dans le cache | mesurée | contexte mal réutilisé |
| tokens de sortie des subagents de la session | mesurée | motifs de dispatch |
| caractères relus, renvoyés ou réécrits au-delà de la première fois, divisés par quatre | estimée | exploration répétée, commandes répétées, éditions à répétition |
| tokens de travail de la session, ou de toutes les sessions qu'un motif couvre | plafond | session trop large, projet réexploré, données anciennes sans tailles |

Le lecteur ne relève que la taille d'un résultat d'outil, jamais son texte.
Constats et motifs sont classés par base, puis par tokens : un plafond dit où
un motif s'est produit, pas ce qu'il a coûté, et il ne passe donc jamais
devant un coût mesuré ou estimé. Chaque constat nomme aussi l'action qui le
traite et le skill qui en porte la méthode, comme `token-optimization`,
`task-complexity`, `model-routing` ou `codebase-mapping`. La ligne de commande
affiche les motifs dans `--report`.

Chaque écran lit la période choisie dans l'en-tête, 7, 30 ou 90 jours ou tout
l'historique, sauf quand un panneau précise qu'il couvre tout l'historique. La
page existe en anglais et en français, en clair et en sombre, et chaque
graphique a son tableau équivalent.

## Rapports et export

Deux exports, produits dans le navigateur à partir des données chargées, sans
aucune écriture de fichier côté serveur : **Exporter le rapport** écrit un
rapport Markdown de la période choisie (consommation par type, constats
classés par tokens en jeu avec leur action, conformité des tiers,
installation comparée au repository), et **Exporter les données** écrit
toutes les données en JSON. Les deux ne contiennent que des chiffres agrégés,
jamais le contenu des transcripts.

## Langue et thème

Anglais et français, changés à la volée et mémorisés par navigateur, l'anglais
servant de repli. Le thème suit le système par défaut et peut être forcé en
clair ou en sombre, choix lui aussi mémorisé. Les deux ne sont stockés que
dans le navigateur.

Architecture, flux de données, table des détections du conseiller et points
d'extension : `docs/control-center-evolution.md`, en anglais.

## Ce qu'il lit, et avec quelle honnêteté

| Source | Produit | Honnêteté |
|---|---|---|
| transcripts de session | sessions, tokens, modèles, outils, appels de skills, ventilations par projet et par jour | chiffres réels enregistrés ; un transcript sans message de l'assistant compte pour zéro, ce qui est la vérité |
| transcripts des subagents et leurs fichiers meta | la part des agents dans la consommation, le modèle sur lequel chaque agent a vraiment tourné, son type | chiffres réels enregistrés ; seuls le type d'agent et le modèle demandé sont lus dans un fichier meta, jamais sa description ; un transcript sans meta utilisable est compté comme non attribué |
| le repository de la suite, s'il est trouvé | les skills et agents que contient la suite, comparés à l'installation | lu dans les arbres du repository ; s'il est absent, aucune comparaison n'est affichée |
| le dossier des skills | skills installés par catégorie | un listage de dossier, pas une supposition |
| le dossier des agents | agents installés | idem |
| le fichier de configuration | les champs non secrets, pour affichage, et `model_routing.strongest` pour la conformité des tiers | les clés qui ressemblent à des identifiants sont écartées par précaution, même si le fichier ne contient aucun secret par contrat |
| `agent-tiers.md` de `model-routing` | la règle de tier de chaque agent, pour la conformité des tiers | lu dans le repository, ou dans la copie installée ; seules les règles plancher sont jugées |
| résultats d'outils dans les transcripts | la taille de ce qu'un fichier relu ou une commande répétée a renvoyé | la longueur seule, jamais le texte |
| le résumé de l'apprentissage des sessions, `summary.json` | incidents non revus par type et par responsable, mesures par semaine, règles à revoir | des comptes seulement, chaque clé vérifiée ; les incidents, qui citent ce qui a été tapé, ne sont jamais lus |

Les comptes de tokens incluent les lectures et les écritures du cache quand le
runtime les a enregistrées, étiquetées comme telles. Les appels de skills ne
comptent que les appels explicites à l'outil `Skill` ; un skill utilisé
implicitement n'est pas compté, et la page le dit plutôt que de deviner.

## Confidentialité

- Le serveur écoute sur la boucle locale, jamais sur une interface publique.
- Il lit les transcripts et la configuration et ne garde aucune donnée à lui :
  il n'a donc rien de propre à fuiter ni à effacer. L'écran Sources et
  confidentialité le dit et, quand on lui demande d'effacer les données
  dérivées, explique qu'il n'en garde aucune et nomme le dossier des
  transcripts que l'utilisateur peut vider lui-même.
- Le lecteur de configuration n'émet jamais un identifiant.

## Fichiers

```
control-center/
  server.py        serveur HTTP de la bibliothèque standard, boucle locale
                   uniquement, recherche d'un port libre
  reader.py        lit les transcripts, les skills et agents installés, le
                   repository et la configuration ; compte des tokens,
                   inventaire, conformité des tiers ; rapport en terminal
  advisor.py       analyse pure : constats avec leurs tokens en jeu
  learning.py      apprentissage des sessions : incidents tirés des transcripts, sans modèle
  app.html         la page unique et autonome, CSS et SVG intégrés
  test_reader.py   tests du lecteur, assertions simples
  test_advisor.py  tests du conseiller, assertions simples
  test_learning.py tests de l'apprentissage, assertions simples
  README.md        usage, options, confidentialité
```

## Prérequis

Python 3.8 ou plus récent, présent sur la plupart des systèmes. Aucune autre
dépendance, et aucun accès réseau.
