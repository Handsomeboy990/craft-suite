#!/usr/bin/env python3
"""Suggest a project profile from a repository's manifests, with the evidence.

    python3 profile_guess.py <repository> [--json]

The profiles are those of resources/project-profiles.md: landing,
frontend-app, fullstack, api. The script reads manifests and a few folder
names, never source files, and only suggests: the owner confirms the profile
before the first feature. A landing is never suggested, because nothing in a
manifest tells a landing from the first page of an application; the hints
that point at one are listed for the owner instead.
"""

import json
import os
import re
import sys

SKIP = {"node_modules", ".git", "dist", "build", ".next", ".venv", "venv", "vendor", "target"}

FRONT = {
    "react": "React", "next": "Next.js", "vue": "Vue", "nuxt": "Nuxt", "svelte": "Svelte",
    "@sveltejs/kit": "SvelteKit", "astro": "Astro", "solid-js": "Solid", "@angular/core": "Angular",
    "@remix-run/react": "Remix", "preact": "Preact", "lit": "Lit",
}
BACK = {
    "express": "Express", "fastify": "Fastify", "@nestjs/core": "NestJS", "koa": "Koa", "hono": "Hono",
    "@hapi/hapi": "hapi", "fastapi": "FastAPI", "django": "Django", "flask": "Flask",
    "starlette": "Starlette", "rails": "Rails", "sinatra": "Sinatra", "laravel/framework": "Laravel",
    "symfony/framework-bundle": "Symfony", "github.com/gin-gonic/gin": "Gin",
    "github.com/labstack/echo/v4": "Echo", "github.com/gofiber/fiber/v2": "Fiber",
    "actix-web": "actix-web", "axum": "axum", "rocket": "Rocket",
}
DATA = {
    "prisma": "Prisma", "@prisma/client": "Prisma", "drizzle-orm": "Drizzle", "typeorm": "TypeORM",
    "sequelize": "Sequelize", "mongoose": "Mongoose", "knex": "Knex", "kysely": "Kysely",
    "pg": "node-postgres", "mysql2": "mysql2", "better-sqlite3": "SQLite", "@supabase/supabase-js": "Supabase",
    "sqlalchemy": "SQLAlchemy", "psycopg": "psycopg", "psycopg2": "psycopg2", "psycopg2-binary": "psycopg2",
    "asyncpg": "asyncpg", "sqlmodel": "SQLModel", "peewee": "peewee", "activerecord": "Active Record",
    "doctrine/orm": "Doctrine", "gorm.io/gorm": "GORM", "github.com/jackc/pgx/v5": "pgx",
    "diesel": "Diesel", "sqlx": "sqlx",
}
# A meta-framework renders on a server; it is a back end only when the
# repository has server routes of its own.
SERVER_ROUTES = ("app/api", "pages/api", "src/app/api", "src/pages/api", "server/api",
                 "src/routes/api", "app/routes/api")


def _walk_manifests(root, names, depth=3):
    base = root.rstrip(os.sep).count(os.sep)
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        if d.count(os.sep) - base >= depth:
            dirs[:] = []
        for f in files:
            if f in names:
                yield os.path.join(d, f)


def read_dependencies(root):
    """{dependency name: manifest path relative to root} across the repository."""
    deps = {}

    def add(name, path):
        name = name.strip().lower()
        if name and name not in deps:
            deps[name] = os.path.relpath(path, root)

    for path in _walk_manifests(root, {"package.json", "composer.json"}):
        try:
            with open(path) as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        for key in ("dependencies", "devDependencies", "peerDependencies", "require", "require-dev"):
            for name in data.get(key) or {}:
                add(name, path)
    for path in _walk_manifests(root, {"requirements.txt", "pyproject.toml", "Pipfile",
                                       "Gemfile", "go.mod", "Cargo.toml"}):
        try:
            with open(path, errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        name = os.path.basename(path)
        if name == "requirements.txt":
            for line in text.splitlines():
                m = re.match(r"\s*([A-Za-z0-9_.\-]+)", line.split("#")[0])
                if m:
                    add(m.group(1), path)
        elif name in ("pyproject.toml", "Pipfile"):
            for m in re.finditer(r"""["']?([A-Za-z0-9_.\-]+)\s*(?:\[[^\]]*\])?\s*(?:[<>=~!^]=?|["']?\s*=)""", text):
                add(m.group(1), path)
            for m in re.finditer(r"""["']([A-Za-z0-9_.\-]+)(?:\[[^\]]*\])?\s*(?:[<>=~!;].*)?["']""", text):
                add(m.group(1), path)
        elif name == "Gemfile":
            for m in re.finditer(r"""^\s*gem\s+["']([^"']+)["']""", text, re.M):
                add(m.group(1), path)
        elif name == "go.mod":
            for m in re.finditer(r"^\s*(?:require\s+)?([a-z0-9.\-]+\.[a-z]{2,}/[^\s]+)\s+v", text, re.M):
                add(m.group(1), path)
        elif name == "Cargo.toml":
            section = None
            for line in text.splitlines():
                s = line.strip()
                if s.startswith("["):
                    section = s
                    continue
                if section and "dependencies" in section:
                    m = re.match(r"([A-Za-z0-9_\-]+)\s*=", s)
                    if m:
                        add(m.group(1), path)
    return deps


def suggest(root):
    deps = read_dependencies(root)
    found = {kind: sorted({(label, deps[name]) for name, label in table.items() if name in deps})
             for kind, table in (("front", FRONT), ("back", BACK), ("data", DATA))}
    routes = [r for r in SERVER_ROUTES if os.path.isdir(os.path.join(root, r))]
    for d, dirs, _files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        if os.path.relpath(d, root).count(os.sep) >= 3:
            dirs[:] = []
        for r in SERVER_ROUTES:
            p = os.path.join(d, r)
            if d != root and os.path.isdir(p):
                routes.append(os.path.relpath(p, root))
    routes = sorted(set(routes))
    front, back, data = bool(found["front"]), bool(found["back"]) or bool(routes), bool(found["data"])

    if back and front:
        profile = "fullstack"
    elif back or (data and not front):
        profile = "api"
    elif front and data:
        profile = "fullstack"
    elif front:
        profile = "frontend-app"
    else:
        profile = None

    hints = []
    if os.path.isfile(os.path.join(root, "index.html")) and not deps:
        hints.append("index.html with no manifest: a static page")
    if ("Astro", deps.get("astro")) in found["front"] and not back and not data:
        hints.append("Astro with no back end or data layer: often a static site")
    if profile == "frontend-app" and not data:
        hints.append("no data layer and no server routes: if it is one page of content, it is a landing")

    evidence = ([f"front end: {l} ({p})" for l, p in found["front"]]
                + [f"back end: {l} ({p})" for l, p in found["back"]]
                + [f"server routes: {r}" for r in routes]
                + [f"data layer: {l} ({p})" for l, p in found["data"]])
    return {
        "suggested": profile,
        "evidence": evidence,
        "landing_hints": hints,
        "confirm": "the owner confirms the profile before the first feature; a landing is chosen, never guessed",
    }


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1 or not os.path.isdir(args[0]):
        print(__doc__.strip().splitlines()[2].strip())
        return 2
    result = suggest(os.path.abspath(args[0]))
    if "--json" in argv:
        print(json.dumps(result, indent=1))
        return 0
    print(f"Suggested profile: {result['suggested'] or 'none, no evidence: ask the owner'}")
    for e in result["evidence"]:
        print(f"  {e}")
    for h in result["landing_hints"]:
        print(f"  hint: {h}")
    print(f"To confirm: {result['confirm']}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
