# tests

Six scripts, no external dependency beyond `python3` and GNU `grep`. All six
must pass before any commit.

```bash
bash tests/validate-structure.sh
bash tests/validate-rules.sh
bash tests/validate-orchestration.sh
bash tests/validate-plugins.sh
bash tests/validate-model-routing.sh
bash tests/validate-counts.sh
```

`install.sh` runs the first one itself and refuses to install a repository
that does not pass it.

## validate-structure.sh

Verifies the mandatory shape of every skill, in every tree.

Per skill:

- `SKILL.md`, `README.md`, a non-empty `examples/`, a non-empty `resources/`;
- a YAML metadata block, with `name`, `description`, `license` and `metadata`,
  and under `metadata`: `category`, `version`, `depends_on`, `outputs`;
- `name` matching the directory, `category` matching the group;
- a description of at least forty characters, so selection has something to
  work with;
- an `Auto-critique` section;
- for `documents/`, `engineering/` and `shared/`, a numbered `Protocol`
  section and an `Interfaces` section;
- a README whose title matches the directory name;
- no duplicate skill name anywhere, since installation is flat and a
  collision would silently lose one.

Repository level: the root files, the expected directories, every tree and
category index, the configuration template, and every file in
`documentation/`.

## validate-rules.sh

Six checks over every Markdown file, `dist/` excluded.

| Check | Scope | Severity |
|---|---|---|
| 1, em dash | every file | error |
| 2, emoji and pictograms | every file | error |
| 3, credential-shaped strings | every file | error |
| 4, hardcoded personal identity | the four skill trees | error |
| 5, straight quotes in French prose | `writing/` only | warning |
| 6, repeated exclamation marks | every file | warning |

Check 3 looks for private key headers, live provider keys and token formats.
Check 4 looks for email addresses outside the reserved documentation domains
of RFC 2606 and RFC 6761, because a skill that names a real person has stopped
being reusable.

Check 5 is scoped to `writing/`. The rest of the repository is written in
English, where the straight quote is correct rather than a defect.

The arrow block, `U+2190` to `U+21FF`, is rejected by check 2 alongside emoji.
Diagrams are written with `->`.

Current state: 0 errors, 1 warning. The warning is a deliberate typographic
counter-example inside a French dialogue rules table.

## validate-orchestration.sh

Fourteen checks on internal coherence.

| # | Check |
|---|---|
| 1 | the system files exist |
| 2 | one classification and one plan per task category |
| 3 | every plan step names a real skill |
| 4 | mandatory gates present, and in the right order |
| 5 | the five reference routing scenarios resolve correctly |
| 6 | fourteen delivery phases, sequential, with approval gates at 02, 05, 10, 14 |
| 7 | no orphan engineering skill, absent from every plan and phase |
| 8 | every declared dependency resolves, in every tree |
| 9 | every `Interfaces` cross reference resolves, in every procedural tree |
| 10 | the forty-eight agent definitions, with their eight mandatory sections |
| 11 | agents cite only real skills |
| 12 | the document pipeline: `document-core` declared, design before production |
| 13 | `shared/` depends on nothing, so every tree can call it |
| 14 | the three agent tables list every agent and name no agent that does not exist |

Checks 8 and 9 resolve skill names across every tree, which is what allows
a documents skill to reference an engineering skill in its `Interfaces`
section without breaking.

Check 13 is the one that keeps `shared/` shared. A dependency added there
would make two trees depend on a third by transitivity.

Check 14 covers three prose tables that must name every agent and that
nothing else checks, so they fall behind silently when an agent is added:

| File | What it must hold |
|---|---|
| `model-routing/resources/agent-tiers.md` | exactly one row per agent, keyed by its first cell |
| `delivery-orchestrator/resources/team-routing.md` | exactly one team row per agent; the chief, `delivery-orchestrator`, is named rather than given a row |
| `engineering-orchestrator/resources/agent-dispatch.md` | every agent named somewhere, so none is unreachable; the chief is exempt, since it dispatches and is never dispatched |

It also fails in the other direction: a row keyed by a name that is not in
`AGENT_NAMES`, and any backticked name in the three files that resolves to no
agent, no skill and no condition id declared in `tier-table.json`.

## validate-plugins.sh

Verifies that the per-domain plugin bundles under `plugins/` are in sync with
the canonical skill trees, and that the marketplace and manifests are well
formed.

| Check | What it verifies |
|---|---|
| 1 | `marketplace.json` and every `plugin.json` are valid JSON |
| 2 | every marketplace source path exists and has a manifest |
| 3 | each plugin's skill set matches what its scope would install, regenerated into a sandbox and compared |
| 4 | every plugin carries its own agents, in sync with the trees |

Check 3 is the one that catches drift: add a skill to a tree and forget to run
`bash plugins/build.sh`, and this fails, naming the domain to rebuild. The trees
are the source of truth; the bundles are generated from them.

## validate-model-routing.sh

Checks the `model-routing` skill's fixtures against its own tier table, with
no live model call, per its `resources/fixtures.json` and
`resources/tier-table.json`.

| Check | What it verifies |
|---|---|
| 1 | each base tier fixture's expected model and effort match the table |
| 2 | each override fixture references a real, declared override condition |
| 3 | each escalation or de-escalation fixture carries a reason and an actual tier change in the stated direction |

Requires only `python3`, reads two JSON files and asserts, no live model call
and no network access.

## validate-counts.sh

Compares the counts written by hand in the documentation against the real
counts on disk, and fails on drift. It counts `SKILL.md` files and agent
definitions, then checks the structured places those numbers are written: the
tree diagrams, the category tables, the installer menus and the totals in
`README.md`, `README.fr.md`, `AGENTS.md`, `documentation/overview.md`,
`overview.fr.md`, `installation.md`, `architecture.md` and
`engineering/README.md`.

It also checks the plugin tables in `README.md`, `README.fr.md` and
`plugins.md`, measured on `plugins/<domain>/skills` rather than on the tree,
because a bundle carries the two cross domain skills and any cross-tree
dependency; the per-scope verification table in `installation.md`, `usage.md`
and `usage.fr.md`; the count written in words at the top of each category
index, which is where `Fifty four` and `Eight` went stale unnoticed; and the
agent total wherever it is spelled out rather than written as a figure.

It also fails when an agent named under "What is not yet built" in
`docs/agents/README.md` turns out to exist as a file under `agents/`.

It does not parse every prose sentence. A check that matches nothing fails on
purpose: it means the counted phrase was reworded and the check needs updating.
Requires GNU `grep` for `-P` (present on the CI runner).

## check-app-js.py

Not one of the six, and not run by the CI job. It parses the inline JavaScript
of `control-center/app.html` and reports syntax and structural problems in a
file that no build step would otherwise check. Run it by hand after editing
that page:

```bash
python3 tests/check-app-js.py
```

`control-center/test_advisor.py` and `control-center/test_reader.py` are the
same kind of thing for the Python side: plain assertions, no test framework,
run with `python3`.

## test-install.sh

The installer's ownership rules, in fresh temporary folders, nothing under
the real home touched: what `.craft-suite-installed` records, a same-name
skill or agent from elsewhere left alone, a link never written through even
with `--force`, an older install taken over, `--remove` limited to what the
list holds, and `--antigravity`.

## test-validators.sh

Proves each of the six validators still catches the defect it exists for.
For every planted fault, a fresh copy of the working tree in a temporary
folder, one defect written into it, and the owning validator run on the
copy, which must fail with the expected message. A first pass runs all six
on an untouched copy, which must pass. The repository itself is never
changed. When a validator gains a check, add its fault here; when a fault
can no longer be planted, the script stops and names it rather than passing.

Both scripts install many times, so they validate the structure once and set
`CRAFT_SKIP_STRUCTURE_CHECK=1`, which `install.sh` honours for them; so does
`validate-plugins.sh`. Never set it otherwise.

## Adding a skill

The six scripts are the acceptance criteria. A new skill passes when:

1. it has the four mandatory elements;
2. its metadata matches its directory and its group;
3. it carries `Auto-critique`, plus `Protocol` and `Interfaces` outside
   `writing/`;
4. its name collides with nothing;
5. its dependencies and cross references resolve;
6. for the engineering tree, it belongs to at least one execution plan or
   delivery phase;
7. its category index and `documentation/skills-guide.md` list it.
   `validate-structure.sh` fails on a skill absent from its own category
   index, and `validate-counts.sh` fails when the count at the top of that
   index no longer matches the table under it.

## Adding an agent

Check 10 fails both for a declared agent with no file and for a file with no
declaration. Add the name to `AGENT_NAMES` in `validate-orchestration.sh` in
the same change as the file.
Check 14 then fails until the agent has its row in `agent-tiers.md` and in
`team-routing.md`, and is reachable from `agent-dispatch.md`.

## After moving anything

Run all six. Some of them resolve paths and fail cleanly by naming what is
missing.
