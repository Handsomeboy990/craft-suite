---
name: living-docs
description: Keeps a project auditable by someone who never saw the sessions that built it. Maintains, in the repository and in the same change as the code, a package map, one class diagram per package, a sequence diagram per flow that matters, and a known issues register, all in Mermaid and Markdown; then a script checks them against the code and fails when a diagram names a class, a method, a property or a participant the code no longer has, when a package is unmapped, or when the register is malformed. Use after any change to a public surface, a flow or a folder layout, and before handing a project to someone else.
license: MIT
metadata:
  category: dev-skills
  version: 1.1.0
  depends_on: [engineering-core, technical-documentation]
  outputs: [package-map, class-diagrams, sequence-diagrams, known-issues-register, docs-check-report]
---

# Living Docs

Documentation written at the end of a long session describes what the agent
remembers. Documentation updated in the change that alters the code describes
the code, and only that kind can be audited. This skill keeps the architecture
of a project readable by an outsider, and makes its drift a failing check
rather than a surprise.

`technical-documentation` writes the readme, the setup, the API reference and
the runbooks. `codebase-mapping` builds the map agents consult. This skill owns
the architecture an outsider reads in the repository, and the script that
proves it still matches.

The script, `resources/scripts/docs_check.py`, needs `python3` only; its
tests, `test_docs_check.py`, ship beside it. Below, `<skill>` is the directory
this file is in.

## 1. Layout

```
docs/
  architecture/
    packages.md              the package map
    <package>/classes.md     one class diagram per package
    flows/<flow>.md          one sequence diagram per flow that matters
  KNOWN_ISSUES.md            what is broken or limited, open and fixed
```

Where the project already keeps these elsewhere, its place wins and the script
is pointed at it with `--docs`. Starting points are in `resources/templates/`.
Diagrams are Mermaid: rendered by the common forges and editors, diffable, no
tool to install.

Proportion: a static site has no package map to keep; a front-end application
draws class diagrams for its logic packages only; a service or a full stack
application keeps all four.

## 2. Packages

A package is a folder with one responsibility and a public surface: a module, a
domain folder, a Python package. `packages.md` lists each one with its path,
its responsibility in one sentence, what it depends on and what depends on it,
and a Mermaid `flowchart` of the dependencies.

When a change makes a folder hold two responsibilities, split it and update the
map in the same change. A dependency cycle between packages is a known issue,
not a drawing detail.

## 3. Class diagrams

One `classDiagram` per package, in `architecture/<package>/classes.md`:

- the types that form the package's surface and its core logic, with their
  public members and their relations; private helpers and generated code are
  left out;
- a `%% source: <path>` line, the folder or files the diagram describes;
- a `%% external: A, B` line for names the code uses but does not own, such as
  a framework type.

The script checks every type, every relation end and every member: a method by
the name before its parenthesis, a property by any of its words, since Mermaid
allows both `+String owner` and `+owner String`. A member is looked for inside
the body of its own type, by brace matching or by indentation for Python, so a
`status` key elsewhere in the code does not hide a renamed property. A name
listed as external that the code does define is warned: `%% external:` is for
names the code does not own, never a way to silence the check.

## 4. Sequence diagrams

One `sequenceDiagram` per flow a reviewer must understand: authentication,
every movement of money, every multi-step business process, every webhook.
Draw the error branch with `alt` and `else`. Name participants after real types
so the script can match them; it reads `participant` and `actor` lines and both
ends of every message, with `%% source:` on the flow's main files and
`%% external:` for the people and outside systems.

## 5. Known issues

`KNOWN_ISSUES.md` is the register `test-integrity` fills from its limitation
questions, its mutation survivors and its tamper findings, in the format of
`test-integrity/resources/limitations-register.md`. A fixed row stays, with
its fix: an outsider must see what was broken, not only what is.

The script finds the `Id` column by its header name, so a project that kept
another column layout is checked against it, and it ignores any other table in
the file, a severity legend for instance. It fails on an empty cell, an id that is
not `KI-NNN` or an id used twice, and warns when a `path:line` points at a file
or a line that is gone.

## 6. When to update

In the change that alters the code, never at the end:

| The change | Update |
|---|---|
| a public type, member or relation added, renamed or removed | that package's class diagram |
| a new flow, or the order of a flow's steps | its sequence diagram |
| a folder added, split or moved | `packages.md`, and the diagrams' source lines |
| a defect found and not fixed now | a known issues row |
| a known issue fixed | its row, with the change that fixed it |

## 7. Check

```
python3 <skill>/resources/scripts/docs_check.py . --package-root src/modules
```

`--package-root` names a folder whose every subfolder is a package; repeat it
for several. A package counts as listed only in a cell of the map's table, by
its name or a path ending with it, not in the prose around it. Exit status: 0 with no error, 1 with errors, 2 when the docs
directory is missing. It also warns when a package has no class diagram yet,
and when git shows a source changed after its diagram was last committed.

Fix the docs or the code, never the checker. In a pipeline, run it on every
pull request beside the tests.

## 8. Language

Prose in the project's documentation language, `language.documentation` in
the configuration. Type, member and file names exactly as the code spells
them, in any language.

## 9. Prohibitions

- Never document a type, a member or a flow the code does not have.
- Never leave a diagram without its source line, or list a name as external to
  silence the check when the code does own it.
- Never delete a fixed known issue.
- Never update the docs in a later change than the code they describe.

## 10. Protocol

1. Read the change's file list and classify each file with section 6.
2. Update the class diagrams of every package whose surface changed.
3. Update the sequence diagrams of every flow whose steps changed.
4. Update `packages.md` for every folder added, split or moved.
5. Add or update the known issues rows the change produced or fixed.
6. Run the check; fix every error, read every warning.
7. Put the check's output in the change's report.

## 11. Auto-critique

Score from 0 to 5: diagrams match the code, every flow that matters is drawn,
the package map is complete, the register is complete and honest, updated in
the same change, the check run and its output kept.

Threshold: no axis below 3, average at least 4. Automatic failure: a check
error left in place, or an external line hiding a name the code owns.

## 12. Interfaces

- Upstream: `engineering-core`, `technical-documentation` for the rest of the
  documentation, `codebase-mapping` when a map already exists to start from.
- Lateral: `test-integrity`, which fills the register; `decision-records` for
  the why behind a structure the diagrams show; `code-review-protocol`, which
  reruns the check.
- Downstream: `project-continuity`, `client-handover`.
