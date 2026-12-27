<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo/lockup-dark.png">
    <img src="docs/assets/logo/lockup-light.png" alt="Craft Suite" width="360">
  </picture>
</p>

# Craft Suite

**Le métier, encodé.** 208 skills et 49 agents qui tiennent un agent à un
standard professionnel : écrire, produire des documents, construire un
logiciel, automatiser, le sécuriser, le confronter au droit du numérique du
pays où il est déployé, chercher, mener une recherche d'emploi, évaluer des
opportunités, présenter un projet en vidéo, gagner en visibilité, et relire
son propre travail.

[English version](README.md) | [Documentation complète](documentation/overview.fr.md)

## Pourquoi

Un agent à qui l'on demande un chapitre, une lettre ou un endpoint produira
quelque chose de plausible du premier coup. Plausible n'est pas correct, et
l'écart n'apparaît que plus tard : à l'échéance, entre les mains du lecteur, en
production.

Ce ne sont pas des prompts. Chaque skill est une procédure numérotée, avec ses
critères de décision, sa grille de notation, un seuil déclaré de ce qui compte
comme terminé, et la liste explicite de ce qu'elle refuse de faire.

## Installation

Par le marketplace de plugins, un domaine à la fois :

```
/plugin marketplace add Handsomeboy990/craft-suite
/plugin install craft-engineering
```

Ou tout d'un coup, dans `~/.claude/skills`. Les skills et les agents sont du
Markdown, l'installeur est du shell, et rien d'autre n'est nécessaire pour s'en
servir. Seuls le Control Center et le rapport, tous deux optionnels, demandent
en plus `python3`.

```bash
git clone https://github.com/Handsomeboy990/craft-suite.git
cd craft-suite
bash install.sh              # un menu, choisissez vos arbres
bash install.sh --all        # ou prenez tout, skills et agents
bash install.sh --configure
```

Pour mettre à jour, `git pull` sur `main` puis relancez la même portée. Pour
repartir propre, voir [Réinstaller de zéro](documentation/installation.fr.md#réinstaller-de-zéro).

`--configure` demande qui vous êtes, quelle langue parlent vos lecteurs, et
quelles étapes l'agent peut exécuter seul plutôt que vous rendre. Aucune valeur
propre à un utilisateur n'est codée en dur dans un skill.

Installations ciblées : `--writing`, `--documents`, `--dev`, `--security`,
`--research`, `--career`, `--opportunity`, `--media`, `--growth`, `--shared`, `--agents`, `--all`,
`--no-agents`, `--remove`, `--antigravity`, `--force`. Première visite : commencez par
[documentation/usage.fr.md](documentation/usage.fr.md).

## Les neuf plugins

Deux comptes, parce qu'ils répondent à deux questions. « Domaine », c'est ce que
l'arbre contient. « Installé », c'est ce qui arrive sur le disque : le domaine,
les deux skills communs que tous les arbres appellent, et toute dépendance
inter-arbres déclarée par ces skills.

| Plugin | Ce que devient l'agent | Domaine | Installé |
|---|---|---|---|
| `craft-writing` | romancier, scénariste, éditeur, critique, correcteur | 42 | 44 |
| `craft-documents` | rédacteur technique, auteur de rapports, producteur de PDF, responsable éditorial, community manager | 9 | 11 et 1 agent |
| `craft-engineering` | une équipe de livraison, de la spécification à la production | 103 | 105 et 37 agents |
| `craft-security` | ingénieur défensif, et auditeur sur autorisation écrite | 15 | 21 et 6 agents |
| `craft-research` | chercheur qui ne cite que ce qu'il a réellement lu | 6 | 8 et 5 agents |
| `craft-career` | recherche d'emploi qui n'invente jamais une offre | 7 | 9 |
| `craft-opportunity` | idées, hackathons, clients, marchés | 9 | 11 |
| `craft-media` | vidéos de démo et de présentation d'un projet, avec voix off et animations | 7 | 9 et 2 agents |
| `craft-growth` | visibilité search et answer-engine, gagnée sur preuves | 8 | 10 |

Chaque plugin est autonome, et c'est pourquoi la seconde colonne est plus
grande. Le bundle security est le seul qui va aujourd'hui chercher dans un autre
arbre : son `vulnerability-assessment` déclare `security-audit`, qui vit dans
l'arbre engineering, donc le bundle emporte ce skill et les trois dont il dépend
à son tour. Le plugin engineering embarque 37 des 49 agents. Les outils de
sécurité sans rôle dans la séquence de livraison, `web-auditor`,
`penetration-tester`, `reverse-engineer` et la paire `pentest-attacker` et
`pentest-verifier`, partent avec `craft-security`, aux côtés de
`security-engineer`, que les deux plugins emportent. Les outils de recherche,
`researcher`, `data-collection-engineer`, `stack-watcher`,
`vulnerability-watcher` et `library-scout`, partent avec `craft-research` ;
`library-scout` part aussi avec `craft-engineering`.
`community-manager` porte les deux skills de communication de l'arbre documents
et part avec `craft-documents`.

## Ce que « terminé » veut dire ici

| Vous demandez | Ce que l'agent doit faire avant de dire que c'est fini |
|---|---|
| Corrige ce bug | le reproduire, nommer la cause à un fichier et une ligne, corriger, et ajouter un test qui échoue sans le correctif |
| Construis cet endpoint | fixer le contrat d'abord, puis implémenter, puis passer une revue indépendante avec un test exécuté et observé |
| Écris-moi un rapport | nommer le destinataire, commencer par la conclusion, attribuer chaque chiffre, et énoncer l'incertitude au lieu de la lisser |
| Produis un PDF | rendre les pages et les regarder : coupures, orphelines, tableaux cassés, glyphes manquants |
| Rédige ce chapitre | passer le protocole d'autocritique, puis au moins un skill de révision, avant que le texte soit dit terminé |
| Trouve-moi un emploi | tracer chaque offre jusqu'à une source vivante ou la retirer, et ne rien affirmer que le candidat ne puisse soutenir |
| Livre ça | neuf portes de préparation, et aucune mise en production annoncée avant qu'un parcours réel ait été exercé |
| Chiffre ce projet | dire d'abord s'il peut marcher et quoi construire en premier, puis chiffrer ce périmètre avec vos propres tarifs configurés, jamais sous votre plancher |

Deux skills n'appartiennent à aucun domaine et sont appelés par tous.
[project-brief](shared/project-brief/) tourne avant le travail et produit
l'accord auquel il sera mesuré. [self-critique](shared/self-critique/) tourne
après, choisit les rôles professionnels qui recevraient réellement le résultat,
et corrige ce qu'il trouve au lieu de le signaler.

## Ce que le système refuse

```
deviner ce que le dépôt permet d'établir
affirmer sans avoir exécuté
écrire une commande dans un document sans l'avoir lancée d'abord
inventer une référence légale, un numéro d'enregistrement ou une institution
écrire du code de production avant que l'architecture soit approuvée
affaiblir un test pour obtenir un pipeline vert
lancer une instruction destructrice sans compter les lignes d'abord
déclarer un déploiement réussi sans avoir exercé un parcours
livrer un PDF dont les pages n'ont jamais été rendues ni regardées
attribuer un commit à un outil
chiffrer une vision, ou un devis sur un tarif que personne n'a configuré
modifier un skill d'après vos sessions avant votre accord
```

Deux interdictions valent pour tout fichier du dépôt, celui-ci compris : aucun
emoji, aucun tiret cadratin. Les deux sont vérifiées par
`tests/validate-rules.sh` en intégration continue.

## Où aller ensuite

| | |
|---|---|
| La suite entière, arbre par arbre | [documentation/overview.fr.md](documentation/overview.fr.md) |
| Quel skill me faut-il | [documentation/skills-guide.md](documentation/skills-guide.md) |
| Options d'installation en détail | [documentation/installation.fr.md](documentation/installation.fr.md) |
| Référence de configuration | [documentation/configuration.fr.md](documentation/configuration.fr.md) |
| Plugins, et comment les bundles sont générés | [documentation/plugins.md](documentation/plugins.md) |
| Les 49 agents | [documentation/agents.md](documentation/agents.md) |
| Architecture du dépôt | [documentation/architecture.md](documentation/architecture.md) |
| Tableau de bord local d'utilisation, en tokens, et apprentissage des sessions | [documentation/control-center.fr.md](documentation/control-center.fr.md) |
| Les sources de la vidéo de démo et les captures d'écran | [docs/demo/README.md](docs/demo/README.md), [docs/assets/screenshots/fr](docs/assets/screenshots/fr) |
| La suite du travail | [docs/ROADMAP.md](docs/ROADMAP.md) |
| Où en est le travail | [CONTINUITY.md](CONTINUITY.md) |
| Contribuer | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Historique | [CHANGELOG.md](CHANGELOG.md) |

## Philosophie

- La contrainte produit le style. Les règles retirent du bruit, pas de la liberté.
- Un texte se juge à son effet, jamais à son intention.
- Un système se juge à ce qui a été exécuté, jamais à ce qui a été prévu.
- La cohérence est une forme de respect, pour le lecteur comme pour le prochain ingénieur.
- Toute règle énoncée doit être vérifiable par une procédure explicite.
- La sévérité critique est un service, pas une posture.

## Auteur

**Lauret Chacha**

| | |
|---|---|
| GitHub | [@Handsomeboy990](https://github.com/Handsomeboy990) |
| Portfolio | [lauret-chacha.vercel.app](https://lauret-chacha.vercel.app) |
| LinkedIn | [in/lauret-chacha](https://linkedin.com/in/lauret-chacha) |
| Email | lauretchacha@gmail.com |

## Licence

MIT. Voir [LICENSE](LICENSE).

Copyright (c) 2026 Lauret Chacha (Handsomeboy990).
