#!/usr/bin/env python3
"""Check that a project's living architecture docs still match its code.

Reads files, and git when the project is a repository; needs only python3.

    python3 docs_check.py .                              # docs/ in the project
    python3 docs_check.py . --package-root src/modules   # and its package map
    python3 docs_check.py . --docs documentation --json

Errors, which fail the check:
  - a class or sequence diagram with no `%% source: <path>` line, or a source
    path that does not exist;
  - a class, a member, a relation end or a participant the diagram names that
    nothing under its source defines (a name the code does not own is listed
    on a `%% external: A, B` line instead);
  - a package folder under a --package-root that packages.md does not list;
  - a known issues row with an empty cell, an id that is not KI-NNN, or an id
    used twice.
Warnings, which do not:
  - a package with no class diagram yet;
  - a known issue whose `path:line` points at a file or a line that is gone;
  - a diagram older than the last commit that changed its source.

Exit status: 0 with no error, 1 with errors, 2 when the docs directory is
missing altogether.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

BLOCK = re.compile(r"```mermaid\s*\n(.*?)```", re.S)
SOURCE = re.compile(r"^\s*%%\s*source:\s*(.+?)\s*$", re.M)
EXTERNAL = re.compile(r"^\s*%%\s*external:\s*(.+?)\s*$", re.M)
CLASS_DECL = re.compile(r"^\s*class\s+([A-Za-z_]\w*)", re.M)
CLASS_BODY = re.compile(r"^\s*class\s+([A-Za-z_]\w*)\s*(?:~[^~]*~)?\s*\{(.*?)\}", re.M | re.S)
METHOD_NAME = re.compile(r"([A-Za-z_]\w*)\s*\(")
WORD = re.compile(r"[A-Za-z_]\w*")
RELATION = re.compile(
    r"^\s*([A-Za-z_]\w*)\s*(?:\"[^\"]*\"\s*)?"
    r"(?:<\|--|--\|>|\*--|--\*|o--|--o|-->|<--|\.\.>|<\.\.|\.\.\|>|<\|\.\.|--|\.\.)"
    r"\s*(?:\"[^\"]*\"\s*)?([A-Za-z_]\w*)", re.M)
PARTICIPANT = re.compile(r"^\s*(?:participant|actor)\s+([A-Za-z_]\w*)", re.M)
MESSAGE = re.compile(r"^\s*([A-Za-z_]\w*)\s*(?:-->>|->>|-->|->|--x|-x|--\)|-\))\s*[+-]?\s*([A-Za-z_]\w*)\s*:", re.M)
SOURCE_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".prisma", ".java", ".kt",
              ".go", ".cs", ".rb", ".php", ".rs", ".swift"}
# Tool output only: a business package may well be called "reports" or "build".
SKIP_DIRS = {"node_modules", ".git", "dist", ".next", "__pycache__", ".venv", "venv",
             "coverage", ".stryker-tmp", "mutants", "target"}
MERMAID_WORDS = {"note", "class", "classDiagram", "direction", "namespace", "link", "click",
                 "style", "cssClass", "callback"}
PATH_LINE = re.compile(r"`?([\w./-]+\.\w+):(\d+)`?")
KI_ID = re.compile(r"KI-\d{3,}")


def defines(name, member=False):
    """A pattern matching a definition of name, as a type or as a member."""
    if member:
        return re.compile(
            rf"\b(def|func|fn|function|async)\s+{name}\b"
            rf"|^\s*(?:public|private|protected|static|readonly|async|override|get|set|\s)*{name}\s*[(:=<?!]"
            rf"|\b{name}\s*:\s*", re.M)
    return re.compile(
        rf"\b(class|interface|type|enum|model|def|function|struct|record|object|trait|module)\s+{name}\b"
        rf"|\b(const|let|var|export\s+const)\s+{name}\s*[=:]"
        rf"|\bfunc\s+(\([^)]*\)\s*)?{name}\b")


def source_files(path):
    if path.is_file():
        yield path
        return
    for p in path.rglob("*"):
        if p.is_file() and p.suffix in SOURCE_EXT and not SKIP_DIRS.intersection(p.relative_to(path).parts):
            yield p


def diagram_names(block, kind):
    """(type names, member claims) a diagram makes.

    A member claim is a tuple of candidate names, satisfied when the code
    defines any one of them. A method names itself before its parenthesis.
    An attribute is written `+Type name` or `+name Type` in Mermaid, so any of
    its words may be the name; the claim fails only when none is defined.
    """
    if kind == "sequenceDiagram":
        names = set(PARTICIPANT.findall(block))
        for a, b in MESSAGE.findall(block):
            names.update((a, b))
        return names, set()
    members = set()
    for owner, body in CLASS_BODY.findall(block):
        for line in body.splitlines():
            line = line.strip().lstrip("+-#~").strip()
            if not line or line.startswith(("%%", "<<")):
                continue
            method = METHOD_NAME.match(line)
            if method:
                members.add((owner, (method.group(1),)))
            else:
                words = tuple(w for w in WORD.findall(re.sub(r"<[^>]*>", "", line)) if w not in MERMAID_WORDS)
                if words:
                    members.add((owner, words))
    flat = CLASS_BODY.sub(lambda m: m.group(0).split("{")[0], block)
    flat = re.sub(r"^\s*(%%|note\b).*$", "", flat, flags=re.M)
    types = set(CLASS_DECL.findall(flat))
    for a, b in RELATION.findall(flat):
        types.update((a, b))
    return types - MERMAID_WORDS, members


TYPE_START = r"\b(class|interface|struct|record|object|trait|enum|type|model)\s+{name}\b"


def type_body(text, name):
    """The source of one type's body, so a member is looked for in its own type
    and not anywhere a key of the same name appears. Braced languages by brace
    matching; Python by indentation. None when the type is not found."""
    m = re.search(TYPE_START.format(name=re.escape(name)), text)
    if not m:
        return None
    rest = text[m.end():]
    line_end = rest.find("\n")
    head = rest if line_end < 0 else rest[:line_end]
    if head.rstrip().endswith(":") and "{" not in head:
        start_line = text.rfind("\n", 0, m.start()) + 1
        indent = len(text[start_line:m.start()]) - len(text[start_line:m.start()].lstrip())
        out = []
        for l in rest[line_end + 1:].splitlines():
            if l.strip() and len(l) - len(l.lstrip()) <= indent:
                break
            out.append(l)
        return "\n".join(out)
    open_at = rest.find("{")
    if open_at < 0:
        return head
    depth = 0
    for i, ch in enumerate(rest[open_at:], open_at):
        depth += ch == "{"
        depth -= ch == "}"
        if depth == 0:
            return rest[open_at + 1:i]
    return rest[open_at + 1:]


def git_time(root, *paths):
    try:
        out = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%ct", "--", *paths],
                             capture_output=True, text=True, check=True).stdout.strip()
        return int(out) if out else None
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return None


def check_diagrams(root, docs, errors, warnings):
    arch = docs / "architecture"
    if not arch.exists():
        warnings.append(f"{arch.relative_to(root)}: no architecture docs yet")
        return
    for md in sorted(arch.rglob("*.md")):
        if md.name.startswith("_"):
            continue
        rel = md.relative_to(root)
        for block in BLOCK.findall(md.read_text(errors="replace")):
            head = block.strip().splitlines()[0].strip() if block.strip() else ""
            kind = head.split()[0] if head else ""
            if kind not in ("classDiagram", "sequenceDiagram"):
                continue
            sources = [s.strip() for m in SOURCE.findall(block) for s in m.split(",") if s.strip()]
            if not sources:
                errors.append(f"{rel}: {kind} without '%% source: <path>'")
                continue
            paths = []
            for s in sources:
                p = root / s
                if p.exists():
                    paths.append(p)
                else:
                    errors.append(f"{rel}: source path '{s}' does not exist")
            if not paths:
                continue
            external = {n.strip() for m in EXTERNAL.findall(block) for n in m.split(",")}
            text = "\n".join(f.read_text(errors="replace") for p in paths for f in source_files(p))
            types, members = diagram_names(block, kind)
            for name in sorted(types - external):
                if not defines(name).search(text):
                    errors.append(f"{rel}: '{name}' not defined under {', '.join(sources)}")
            for owner, claim in sorted(members):
                if external.intersection(claim):
                    continue
                body = type_body(text, owner)
                if body is None:
                    continue  # the type itself is already reported missing
                if not any(defines(n, member=True).search(body) for n in claim):
                    errors.append(f"{rel}: member '{' '.join(claim)}' not found in {owner} under {', '.join(sources)}")
            for name in sorted(external):
                if name and defines(name).search(text):
                    warnings.append(f"{rel}: '{name}' is listed as external but the code defines it")
            doc_t, src_t = git_time(root, str(md.relative_to(root))), git_time(root, *sources)
            if doc_t and src_t and src_t > doc_t:
                warnings.append(f"{rel}: its source changed after the diagram was last updated")


def check_packages(root, docs, package_roots, errors, warnings):
    pkg_md = docs / "architecture" / "packages.md"
    listed = pkg_md.read_text(errors="replace") if pkg_md.exists() else ""
    if package_roots and not pkg_md.exists():
        errors.append(f"{pkg_md.relative_to(root)}: missing")
    for r in package_roots:
        base = root / r
        if not base.is_dir():
            errors.append(f"--package-root '{r}' is not a directory")
            continue
        for pkg in sorted(d for d in base.iterdir()
                          if d.is_dir() and d.name not in SKIP_DIRS and not d.name.startswith((".", "_"))):
            cells = {c.strip().strip("`").rstrip("/") for row in listed.splitlines()
                     if row.strip().startswith("|") for c in row.strip().strip("|").split("|")}
            if not any(c == pkg.name or c.endswith("/" + pkg.name) for c in cells):
                errors.append(f"packages.md: package '{r}/{pkg.name}' not listed")
            if not (docs / "architecture" / pkg.name / "classes.md").exists():
                warnings.append(f"{(docs / 'architecture' / pkg.name / 'classes.md').relative_to(root)}: no class diagram yet")


def resolve(root, path):
    """The file a register cites: the path from the project root, or else the
    one file whose path ends with it, since registers often cite a bare name.
    Returns (file or None, number of candidates)."""
    direct = root / path
    if direct.is_file():
        return direct, 1
    suffix = "/" + path.lstrip("./")
    found = [p for p in root.rglob(Path(path).name)
             if p.is_file() and not SKIP_DIRS.intersection(p.relative_to(root).parts)
             and ("/" + p.relative_to(root).as_posix()).endswith(suffix)]
    return (found[0] if len(found) == 1 else None), len(found)


def check_known_issues(root, docs, errors, warnings):
    ki = docs / "KNOWN_ISSUES.md"
    if not ki.exists():
        warnings.append(f"{ki.relative_to(root)}: no known issues register yet")
        return
    header, id_col, seen = None, None, set()
    for n, line in enumerate(ki.read_text(errors="replace").splitlines(), 1):
        s = line.strip()
        if not s.startswith("|"):
            header, id_col = None, None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if re.match(r"^\|\s*:?-", s):
            continue
        if header is None:
            header = cells
            names = [c.lower() for c in cells]
            id_col = names.index("id") if "id" in names else None
            continue
        if id_col is None:
            continue  # a table that is not the register, a legend for instance
        if len(cells) != len(header) or not all(cells):
            errors.append(f"KNOWN_ISSUES.md:{n}: {sum(1 for c in cells if c)} of {len(header)} columns filled")
        ident = cells[id_col] if id_col < len(cells) else ""
        if not KI_ID.fullmatch(ident):
            errors.append(f"KNOWN_ISSUES.md:{n}: id '{ident}' is not KI-NNN")
        elif ident in seen:
            errors.append(f"KNOWN_ISSUES.md:{n}: id {ident} used twice")
        seen.add(ident)
        for path, lineno in PATH_LINE.findall(s):
            target, candidates = resolve(root, path)
            if candidates > 1:
                warnings.append(f"KNOWN_ISSUES.md:{n}: {path} matches {candidates} files; cite it from the project root")
            elif target is None:
                warnings.append(f"KNOWN_ISSUES.md:{n}: {path} no longer exists")
            elif int(lineno) > len(target.read_text(errors="replace").splitlines()):
                warnings.append(f"KNOWN_ISSUES.md:{n}: {path} has no line {lineno} any more")


def check(project, docs_dir="docs", package_roots=()):
    root = Path(project).resolve()
    docs = root / docs_dir
    if not docs.is_dir():
        return None, None
    errors, warnings = [], []
    check_diagrams(root, docs, errors, warnings)
    check_packages(root, docs, list(package_roots), errors, warnings)
    check_known_issues(root, docs, errors, warnings)
    return errors, warnings


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--docs", default="docs", help="the docs directory, relative to the project")
    ap.add_argument("--package-root", action="append", default=[],
                    help="a folder whose every subfolder is a package; repeat for several")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    errors, warnings = check(a.project, a.docs, a.package_root)
    if errors is None:
        print(f"docs_check: no '{a.docs}' directory in {a.project}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"errors": errors, "warnings": warnings}, indent=2))
    else:
        for w in warnings:
            print(f"warn  {w}")
        for e in errors:
            print(f"error {e}")
        print(f"docs_check: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
