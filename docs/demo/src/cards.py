#!/usr/bin/env python3
"""Write the four cards of the demo: the title, the devils-advocate verdict as
it was reported, the Control Center panels, the end.

    python3 cards.py <demo kit> <segments dir> [fr|en]
"""
import base64, sys
demo, out = sys.argv[1:3]
lang = sys.argv[3] if len(sys.argv) > 3 else "fr"
MARK = ('<svg viewBox="0 0 64 64" width="{s}" height="{s}" fill="#7aa7ff"><path fill-rule="evenodd" '
        'd="M6 6H44V17H17V45H58V58H6Z M25 54H28V58H25Z M33 54H36V58H33Z M41 51H44V58H41Z M49 54H52V58H49Z"/></svg>')
BASE = """<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:#111418;color:#e8ebef;font-family:"Noto Sans",sans-serif}}
.c{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:0 140px}}
h1{{font:700 76px "Noto Sans";margin:0;letter-spacing:-1.5px}} h2{{font:600 46px "Noto Sans";margin:0 0 30px}}
p{{font:400 34px/1.45 "Noto Sans";color:#c4cad3;margin:18px 0 0}} li{{font:400 32px/1.45 "Noto Sans";color:#c4cad3;margin:10px 0}}
.tag{{display:inline-block;font:700 24px "Noto Sans";padding:4px 12px;border-radius:6px;margin-right:14px}}
.maj{{background:#3a2c10;color:#f0be5b}} .min{{background:#1f242b;color:#c4cad3}} .ok{{background:#12352a;color:#6fd3a2}}
.small{{font-size:24px;color:#9aa3ae;margin-top:40px}}
</style></head><body><div class="c">{body}</div>
<script>window.__start=()=>setTimeout(()=>{{window.__done=true}},{ms});</script></body></html>"""


def card(name, body, ms):
    open(f"{out}/{name}.html", "w").write(BASE.format(body=body, ms=ms, lang=lang))


def panel(name):
    """The Control Center panel captured in the video's language, the shared
    capture when there is none."""
    import os
    path = f"{demo}/cc/{lang}/{name}"
    return path if os.path.isfile(path) else f"{demo}/cc/{name}"


def img(p):
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()


T = {
 "fr": {
  "tagline": "Des agents qui se vérifient entre eux.",
  "real": "Démo réelle : chaque écran qui suit vient d'une exécution de Claude Code, rien n'est mis en scène.",
  "verdict_title": "Le verdict de devils-advocate, tel qu'il l'a rendu",
  "verdict": [("ok", "tenu", "Les 4 critères tiennent, bornes comprises ; l'UTC est respecté."),
              ("maj", "majeur", "Une date invalide facture le prix plein, sans erreur."),
              ("maj", "majeur", "La spec ne dit pas comment arrondir un 0,5."),
              ("min", "mineur", "Une version en heure locale passe les 18 tests : il manque un test de changement d'heure.")],
  "verdict_note": "Les deux points majeurs demandent une décision de spec, pas un correctif de code.",
  "cc_title": "Le Control Center : chaque agent, son vrai modèle, ses règles",
  "cc_note": "Données locales réelles de la machine du propriétaire, période 7 jours. 0 dispatch sous le plancher de tier.",
  "end": "191 skills, 45 agents, des contrôles qui ne se contentent pas de la parole d'un agent.",
  "end_note": "Projet de démonstration fictif. Exécutions réelles, accélérées pour l'écran.",
 },
 "en": {
  "tagline": "Agents that check each other.",
  "real": "A real demo: every screen that follows comes from a Claude Code run, nothing is staged.",
  "verdict_title": "devils-advocate's verdict, as it reported it",
  "verdict": [("ok", "held", "All 4 criteria hold, boundaries included; UTC is respected."),
              ("maj", "major", "An invalid date charges the full price, with no error."),
              ("maj", "major", "The spec does not say how to round an exact half."),
              ("min", "minor", "A local-time version passes all 18 tests: a daylight saving test is missing.")],
  "verdict_note": "The two major points need a spec decision rather than a code fix.",
  "cc_title": "The Control Center: every agent, its real model, its rules",
  "cc_note": "The owner's real local data, 7 days. 0 dispatches below the tier floor.",
  "end": "191 skills, 45 agents, and checks that do not take an agent's word for it.",
  "end_note": "Fictional demo project. Real runs, sped up for the screen.",
 },
}[lang]

card("c0", f'<div style="display:flex;align-items:center;gap:36px">{MARK.format(s=150)}<h1>Craft Suite</h1></div>'
     f'<p style="font-size:46px;color:#e8ebef;margin-top:46px">{T["tagline"]}</p><p>{T["real"]}</p>', 6000)
card("c5", f'<h2>{T["verdict_title"]}</h2><ul>'
     + "".join(f'<li><span class="tag {c}">{w}</span>{x}</li>' for c, w, x in T["verdict"])
     + f'</ul><p class="small">{T["verdict_note"]}</p>', 9000)
card("c6", f'<h2 style="margin-bottom:20px">{T["cc_title"]}</h2>'
     f'<div style="display:flex;gap:30px;align-items:flex-start"><img src="{img(panel("tiers.png"))}" style="width:820px;border-radius:6px">'
     f'<img src="{img(panel("dispatches.png"))}" style="width:820px;border-radius:6px"></div>'
     f'<p class="small" style="margin-top:22px">{T["cc_note"]}</p>', 9000)
card("c7", f'<div style="display:flex;align-items:center;gap:36px">{MARK.format(s=120)}<h1>Craft Suite</h1></div>'
     f'<p style="color:#e8ebef">{T["end"]}</p><p>github.com/Handsomeboy990/craft-suite</p><p class="small">{T["end_note"]}</p>', 6000)
print("cards written", lang)
