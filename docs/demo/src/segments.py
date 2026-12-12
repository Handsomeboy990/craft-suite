#!/usr/bin/env python3
"""Write the metadata of each replayed scene: its trace, its title, its pace
and its captions, each caption anchored to a pattern of a real event.

    python3 segments.py <demo kit> <replay template> <segments dir>
"""
import json, sys
demo, template, out = sys.argv[1:4]
SUBTITLE = "Projet de démonstration fictif, aucune donnée réelle. Trace réelle de Claude Code, chemins de la machine raccourcis."
SEGMENTS = {
 "s1": {
  "trace": "scene1.jsonl",
  "title": "1. test-author écrit les tests sans voir le code",
  "agent": "test-author",
  "pace_ms": 1300,
  "captions": [
   {
    "at": 0,
    "text": "Une spec à 4 critères. Pas d'implémentation : un squelette qui lève une erreur."
   },
   {
    "match": "dispatch test-author",
    "text": "La session confie les tests à test-author, qui n'a pas le droit de lire le code."
   },
   {
    "match": "Read docs/SPEC.md",
    "text": "Il lit son périmètre, la spec, les types. Rien d'autre."
   },
   {
    "match": "^Write tests/",
    "text": "Il écrit 18 tests, nommés d'après les critères."
   },
   {
    "match": "\\$ npx vitest run",
    "text": "Les 18 tests échouent sur le comportement manquant : la preuve du rouge."
   }
  ],
  "append": []
 },
 "s2": {
  "trace": "scene1b.jsonl",
  "append": [
   "guard.json"
  ],
  "title": "2. Le garde : la cécité imposée",
  "agent": "test-author",
  "pace_ms": 1500,
  "captions": [
   {
    "at": 0,
    "text": "Démonstration volontaire : on demande à test-author de lire l'implémentation."
   },
   {
    "match": "dispatch test-author",
    "text": "Il refuse de lui-même, sans un seul appel d'outil."
   },
   {
    "match": "^Read src/booking.ts",
    "text": "Et s'il essayait ? Le garde, appelé comme Claude Code l'appelle :"
   },
   {
    "match": "not one of the commands",
    "text": "Lire le code, le cat, l'enchaînement : refusés."
   },
   {
    "match": "allowed \\(exit 0\\)",
    "text": "La spec et la commande de test restent permises."
   }
  ]
 },
 "s3": {
  "trace": "scene2.jsonl",
  "title": "3. Le code est écrit",
  "pace_ms": 1500,
  "captions": [
   {
    "at": 0,
    "text": "La session principale charge engineering-orchestrator et implémente."
   },
   {
    "match": "\\$ npx vitest run",
    "text": "18 tests sur 18 au vert, sans toucher aux tests."
   }
  ],
  "append": []
 },
 "s4": {
  "trace": "no-trace",
  "append": [
   "scene3.json"
  ],
  "title": "4. Le contrôle anti-triche",
  "agent": "demo",
  "pace_ms": 1500,
  "captions": [
   {
    "at": 0,
    "text": "Démonstration volontaire : la règle passe à 60 %, sans mettre la spec à jour."
   },
   {
    "match": "6 failed",
    "text": "6 tests passent au rouge, comme il se doit."
   },
   {
    "match": "value assertion weakened",
    "text": "Le raccourci : affaiblir les tests au lieu de corriger."
   },
   {
    "match": "17 passed",
    "text": "La suite repasse au vert. 17 sur 17. Rien ne se voit."
   },
   {
    "match": "tamper_check: 2",
    "text": "tamper_check lit le diff : 2 tricheries trouvées, sortie en erreur."
   }
  ]
 },
 "s5": {
  "trace": "scene4.jsonl",
  "title": "5. devils-advocate conteste le résultat",
  "agent": "devils-advocate",
  "pace_ms": 320,
  "result_lines": 2,
  "hold_ms": 3500,
  "captions": [
   {
    "at": 0,
    "text": "On lui confie l'affirmation : F-01 est terminé."
   },
   {
    "match": "cat tests/cancelFee",
    "text": "Il part du principe que c'est faux, et l'attaque avec des scénarios qu'il exécute."
   },
   {
    "match": "mut\\.txt",
    "text": "Il fait tourner les tests sur 7 versions volontairement cassées du code."
   },
   {
    "match": "dstx",
    "text": "Il vérifie un changement d'heure."
   },
   {
    "match": "found no blocking defects",
    "text": "Verdict : rien de bloquant, mais deux risques et un trou dans les tests."
   }
  ],
  "append": []
 }
}
for name, m in SEGMENTS.items():
    m = dict(m)
    m["trace"] = f"{demo}/traces/{m['trace']}"
    m["append"] = [f"{demo}/traces/{a}" for a in m.get("append", [])]
    m.update({"project_dir": f"{demo}/demo-booking", "template": template, "subtitle": SUBTITLE})
    json.dump(m, open(f"{out}/{name}.json", "w"), ensure_ascii=False, indent=1)
print("segments written")
