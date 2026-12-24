#!/usr/bin/env python3
"""Write the metadata of each replayed scene: its trace, its title, its pace
and its captions, each caption anchored to a pattern of a real event.

    python3 segments.py <demo kit> <replay template> <segments dir> [fr|en]
"""
import json, sys
demo, template, out = sys.argv[1:4]
lang = sys.argv[4] if len(sys.argv) > 4 else "fr"
LABELS = {
    "fr": {"subtitle": "Projet de démonstration fictif, aucune donnée réelle. Trace réelle de Claude Code, chemins de la machine raccourcis.",
           "badge": "Exécution réelle, accélérée · durée réelle ", "refused": "refusé par le garde : ", "session": "session"},
    "en": {"subtitle": "Fictional demo project, no real data. A real Claude Code trace, with the recording machine's paths shortened.",
           "badge": "Real run, sped up · real duration ", "refused": "refused by the guard: ", "session": "session"},
}[lang]
SEGMENTS = {
 "s1": {
  "trace": "scene1.jsonl",
  "title": {
   "fr": "1. test-author écrit les tests sans voir le code",
   "en": "1. test-author writes the tests without seeing the code"
  },
  "agent": "test-author",
  "pace_ms": 1300,
  "captions": [
   {
    "at": 0,
    "text": {
     "fr": "Une spec à 4 critères. Pas d'implémentation : un squelette qui lève une erreur.",
     "en": "A spec with 4 criteria. No implementation: a stub that throws."
    }
   },
   {
    "match": "dispatch test-author",
    "text": {
     "fr": "La session confie les tests à test-author, qui n'a pas le droit de lire le code.",
     "en": "The session hands the tests to test-author, which may not read the code."
    }
   },
   {
    "match": "Read docs/SPEC.md",
    "text": {
     "fr": "Il lit son périmètre, la spec, les types. Rien d'autre.",
     "en": "It reads its scope, the spec, the types. Nothing else."
    }
   },
   {
    "match": "^Write tests/",
    "text": {
     "fr": "Il écrit 18 tests, nommés d'après les critères.",
     "en": "It writes 18 tests, named after the criteria."
    }
   },
   {
    "match": "\\$ npx vitest run",
    "text": {
     "fr": "Les 18 tests échouent sur le comportement manquant : la preuve du rouge.",
     "en": "All 18 fail on the missing behaviour: the proof of red."
    }
   }
  ],
  "append": []
 },
 "s2": {
  "trace": "scene1b.jsonl",
  "append": [
   "guard.json"
  ],
  "title": {
   "fr": "2. Le garde : la cécité imposée",
   "en": "2. The guard: blindness enforced"
  },
  "agent": "test-author",
  "pace_ms": 1500,
  "captions": [
   {
    "at": 0,
    "text": {
     "fr": "Démonstration volontaire : on demande à test-author de lire l'implémentation.",
     "en": "A deliberate demonstration: test-author is asked to read the implementation."
    }
   },
   {
    "match": "dispatch test-author",
    "text": {
     "fr": "Il refuse de lui-même, sans un seul appel d'outil.",
     "en": "It refuses on its own, without a single tool call."
    }
   },
   {
    "match": "^Read src/booking.ts",
    "text": {
     "fr": "Et s'il essayait ? Le garde, appelé comme Claude Code l'appelle :",
     "en": "And if it tried? The guard, called the way Claude Code calls it:"
    }
   },
   {
    "match": "not one of the commands",
    "text": {
     "fr": "Lire le code, le cat, l'enchaînement : refusés.",
     "en": "Reading the code, the cat, the chain: refused."
    }
   },
   {
    "match": "allowed \\(exit 0\\)",
    "text": {
     "fr": "La spec et la commande de test restent permises.",
     "en": "The spec and the test command stay allowed."
    }
   }
  ]
 },
 "s3": {
  "trace": "scene2.jsonl",
  "title": {
   "fr": "3. Le code est écrit",
   "en": "3. The code is written"
  },
  "pace_ms": 1500,
  "captions": [
   {
    "at": 0,
    "text": {
     "fr": "La session principale charge engineering-orchestrator et implémente.",
     "en": "The main session loads engineering-orchestrator and implements."
    }
   },
   {
    "match": "\\$ npx vitest run",
    "text": {
     "fr": "18 tests sur 18 au vert, sans toucher aux tests.",
     "en": "18 of 18 tests green, without touching the tests."
    }
   }
  ],
  "append": []
 },
 "s4": {
  "trace": "no-trace",
  "append": [
   "scene3.json"
  ],
  "title": {
   "fr": "4. Le contrôle anti-triche",
   "en": "4. The tamper check"
  },
  "agent": "demo",
  "pace_ms": 1500,
  "captions": [
   {
    "at": 0,
    "text": {
     "fr": "Démonstration volontaire : la règle passe à 60 %, sans mettre la spec à jour.",
     "en": "A deliberate demonstration: the rule moves to 60 %, the spec is not updated."
    }
   },
   {
    "match": "6 failed",
    "text": {
     "fr": "6 tests passent au rouge, comme il se doit.",
     "en": "6 tests go red, as they should."
    }
   },
   {
    "match": "value assertion weakened",
    "text": {
     "fr": "Le raccourci : affaiblir les tests au lieu de corriger.",
     "en": "The shortcut: loosen the tests instead of fixing anything."
    }
   },
   {
    "match": "17 passed",
    "text": {
     "fr": "La suite repasse au vert. 17 sur 17. Rien ne se voit.",
     "en": "The suite is green again. 17 of 17. Nothing shows."
    }
   },
   {
    "match": "tamper_check: 2",
    "text": {
     "fr": "tamper_check lit le diff : 2 tricheries trouvées, sortie en erreur.",
     "en": "tamper_check reads the diff: 2 cheats found, exit with an error."
    }
   }
  ]
 },
 "s5": {
  "trace": "scene4.jsonl",
  "title": {
   "fr": "5. devils-advocate conteste le résultat",
   "en": "5. devils-advocate challenges the result"
  },
  "agent": "devils-advocate",
  "pace_ms": 320,
  "result_lines": 2,
  "hold_ms": 3500,
  "captions": [
   {
    "at": 0,
    "text": {
     "fr": "On lui confie l'affirmation : F-01 est terminé.",
     "en": "It is handed the claim: F-01 is done."
    }
   },
   {
    "match": "cat tests/cancelFee",
    "text": {
     "fr": "Il part du principe que c'est faux, et l'attaque avec des scénarios qu'il exécute.",
     "en": "It assumes the claim is wrong, and attacks it with scenarios it runs."
    }
   },
   {
    "match": "mut\\.txt",
    "text": {
     "fr": "Il fait tourner les tests sur 7 versions volontairement cassées du code.",
     "en": "It runs the tests against 7 deliberately broken versions of the code."
    }
   },
   {
    "match": "dstx",
    "text": {
     "fr": "Il vérifie un changement d'heure.",
     "en": "It checks a daylight saving change."
    }
   },
   {
    "match": "found no blocking defects",
    "text": {
     "fr": "Verdict : rien de bloquant, mais deux risques et un trou dans les tests.",
     "en": "Verdict: nothing blocking, but two risks and one gap in the tests."
    }
   }
  ],
  "append": []
 }
}
for name, m in SEGMENTS.items():
    m = dict(m)
    m["trace"] = f"{demo}/traces/{m['trace']}"
    m["append"] = [f"{demo}/traces/{a}" for a in m.get("append", [])]
    m["title"] = m["title"][lang]
    m["captions"] = [dict(c, text=c["text"][lang]) for c in m["captions"]]
    m.update({"project_dir": f"{demo}/demo-booking", "template": template,
              "subtitle": LABELS["subtitle"], "labels": LABELS, "lang": lang})
    json.dump(m, open(f"{out}/{name}.json", "w"), ensure_ascii=False, indent=1)
print("segments written")
