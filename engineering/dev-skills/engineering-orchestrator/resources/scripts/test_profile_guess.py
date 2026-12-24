#!/usr/bin/env python3
"""Tests for profile_guess.py. Plain assertions, temporary repositories.

    python3 test_profile_guess.py
"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import profile_guess as pg  # noqa: E402

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print("FAIL  " + name)


def repo(files):
    root = tempfile.mkdtemp(prefix="profile-")
    for rel, content in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if rel.endswith("/"):
            os.makedirs(path, exist_ok=True)
            continue
        with open(path, "w") as fh:
            fh.write(content if isinstance(content, str) else json.dumps(content))
    return root


def guess(files):
    return pg.suggest(repo(files))


r = guess({})
check("no evidence suggests nothing", r["suggested"] is None and r["evidence"] == [])
check("the owner's confirmation is always asked", "confirms" in r["confirm"])

r = guess({"package.json": {"dependencies": {"react": "^19", "vite": "^6"}}})
check("a React app with no back end is a frontend-app", r["suggested"] == "frontend-app")
check("the evidence names the manifest", any("package.json" in e and "React" in e for e in r["evidence"]))
check("a lone front end carries the landing hint", any("landing" in h for h in r["landing_hints"]))

r = guess({"package.json": {"dependencies": {"next": "15", "react": "19"}}})
check("Next.js with no server routes is a frontend-app", r["suggested"] == "frontend-app")
r = guess({"package.json": {"dependencies": {"next": "15"}}, "app/api/": ""})
check("Next.js with server routes is fullstack", r["suggested"] == "fullstack")
check("the server routes are evidence", any("app/api" in e for e in r["evidence"]))

r = guess({"apps/web/package.json": {"dependencies": {"vue": "3"}},
           "apps/api/package.json": {"dependencies": {"@nestjs/core": "10", "@prisma/client": "5"}}})
check("a monorepo with a front and a back is fullstack", r["suggested"] == "fullstack")
check("workspace manifests are read", any("apps/api/package.json" in e for e in r["evidence"]))

r = guess({"package.json": {"dependencies": {"react": "19", "drizzle-orm": "0.3"}}})
check("a front end that owns a data layer is fullstack", r["suggested"] == "fullstack")

r = guess({"requirements.txt": "fastapi==0.115\nsqlalchemy>=2  # orm\n"})
check("FastAPI alone is an api", r["suggested"] == "api")
check("requirements.txt is read with versions and comments", any("SQLAlchemy" in e for e in r["evidence"]))
r = guess({"pyproject.toml": '[project]\ndependencies = ["django>=5", "psycopg[binary]>=3"]\n'})
check("pyproject dependencies are read", r["suggested"] == "api" and any("Django" in e for e in r["evidence"]))
r = guess({"Gemfile": "source 'https://rubygems.org'\ngem 'rails', '~> 8.0'\n"})
check("a Gemfile is read", r["suggested"] == "api")
r = guess({"go.mod": "module x\n\ngo 1.23\n\nrequire (\n\tgithub.com/gin-gonic/gin v1.10.0\n)\n"})
check("go.mod is read", r["suggested"] == "api")
r = guess({"Cargo.toml": '[package]\nname = "x"\n\n[dependencies]\naxum = "0.7"\nserde = "1"\n'})
check("Cargo.toml dependencies are read", r["suggested"] == "api")
r = guess({"Cargo.toml": '[package]\nname = "x"\n\n[features]\naxum = []\n'})
check("a Cargo feature is not a dependency", r["suggested"] is None)
r = guess({"composer.json": {"require": {"laravel/framework": "^11"}}})
check("composer.json is read", r["suggested"] == "api")
r = guess({"package.json": {"dependencies": {"pg": "8"}}})
check("a data layer with no front end is an api", r["suggested"] == "api")

r = guess({"index.html": "<h1>Hi</h1>"})
check("a static page is never suggested as a landing", r["suggested"] is None)
check("but the hint is given", any("static page" in h for h in r["landing_hints"]))
r = guess({"package.json": {"dependencies": {"astro": "5"}}})
check("Astro alone is a frontend-app with a static hint",
      r["suggested"] == "frontend-app" and any("Astro" in h for h in r["landing_hints"]))
check("landing is never a suggestion", all(guess(f)["suggested"] != "landing" for f in (
    {}, {"index.html": "x"}, {"package.json": {"dependencies": {"astro": "5"}}})))

r = guess({"node_modules/express/package.json": {"dependencies": {"express": "4"}},
           "package.json": {"dependencies": {"react": "19"}}})
check("node_modules is never read", r["suggested"] == "frontend-app")
r = guess({"package.json": "{not json"})
check("a broken manifest is skipped", r["suggested"] is None)
r = guess({"a/b/c/d/package.json": {"dependencies": {"express": "4"}}})
check("manifests deeper than three levels are not read", r["suggested"] is None)

print(f"{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
