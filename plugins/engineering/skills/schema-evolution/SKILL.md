---
name: schema-evolution
description: Keeps a database schema fit for the features actually built. Before production the schema is a draft reviewed after every feature, and columns and tables may be dropped, renamed, merged or split, migrations and seeds regenerated; from the first production deployment only expand and contract is allowed. Every change has an entry in a schema ledger that also holds the project's phase, and a script checks the ledger against the change: every migration cited, every removed name gone from the code, and in production no applied migration edited and no destructive step without its expand entry and its row count. Use after any feature that reads or writes data, and before the first production deployment.
license: MIT
metadata:
  category: dev-skills
  version: 1.1.0
  depends_on: [engineering-core, database-design]
  outputs: [schema-review, migrations, schema-ledger, ledger-check-report]
---

# Schema Evolution

The schema written on the first day is a guess. An agent that treats it as
frozen builds every later feature around the guess: a second boolean beside
the first, a JSON column holding what should have been a table. Before
production the schema is a draft that improves with each feature; after it,
every change is staged so that no running version breaks.

`database-design` decides what a good schema is. `database-operations` runs a
statement safely against a live database. `migration-engineering` moves a
system from one store or framework to another. This skill decides when the
schema changes, under which rules for the project's phase, and keeps the record
a reviewer reads to know why it looks the way it does.

The script, `resources/scripts/ledger_check.py`, needs `python3` and `git`;
its tests ship beside it. Below, `<skill>` is the directory this file is in.

## 1. The phase, recorded in the ledger

The ledger, `docs/db/schema-ledger.md` unless the project keeps it elsewhere,
starts with the project's phase:

```
Current phase: pre-production
```

| Phase | Allowed |
|---|---|
| `pre-production` | any change: drop, rename, retype, merge, split, rewrite or squash migrations, reset the local database |
| `production` | expand and contract only: add, backfill, switch reads and writes, then remove in a later release |

When the ledger is missing, ask before the first change. Never assume
`pre-production` for a database that holds anyone's real data, staging
included when staging holds a copy of production.

## 2. Review after each feature

Read the schema (the ORM schema, the migrations, the models) and the queries
the feature added, and answer each in writing:

1. Which column or table does nothing read any more? Search the code.
2. Which data is stored twice and can drift?
3. Which new filter, join or sort runs on an unindexed column?
4. Which type is wrong for its use: money as a float, a status as free text, a
   date without its zone, JSON holding relational data?
5. Which constraint does the code enforce by hand that the database should:
   unique, not null, foreign key, check?
6. Which name no longer matches the domain's vocabulary in the requirements?

A "nothing" is an answer only after the search. The method of any redesign is
`database-design`'s.

## 3. A change before production

1. Change the schema and generate the migration with the project's tool.
2. Update seeds and fixtures in the same change.
3. Update the code that used the old shape.
4. Reset the local database and run the full suite.
5. Add a ledger entry, `resources/ledger-entry.md`, with every removed name on
   its `Removed` line.
6. Update the package's class diagram (`living-docs`).
7. Run the check:

```
python3 <skill>/resources/scripts/ledger_check.py --base <the branch it merges into>
```

Squashing the migrations into one baseline is allowed, and worth it when the
folder has become noise. Record it in the ledger.

## 4. Before the first production deployment

1. Squash to a clean baseline if it has not been done.
2. Review the whole schema with section 2.
3. Change the phase line to `production` only with the owner's approval, and
   record the date and the approver in a ledger entry.

## 5. A change in production

Never drop, rename or retype in one step. The four steps, each its own release:

```
expand     add the new shape beside the old; the code writes both
backfill   copy the old data into the new shape, batched (database-operations)
switch     the code reads the new shape; the old one is written, never read
contract   remove the old shape, in a later release
```

The contract entry names the expand entry it ends, `Expand: <its heading>`,
and the rows it touches, `Rows affected: <count, and when it was counted>`,
counted with `database-operations`'s destructive statement protocol. An
applied migration is never edited: a mistake is fixed by a new migration.

## 6. Check

`ledger_check.py` fails when:

- a migration added or changed since the branch left its base is cited by no
  ledger entry, Prisma, Alembic, Rails, Drizzle and plain SQL folders included;
- a name an entry added in this change lists as removed is still used in the
  code (migrations and the ledger are history, not use; backticks and a note in
  parentheses are ignored; older entries are not re-checked against new code);
- in production, an applied migration was edited, renamed or deleted, or a
  destructive migration's entry has no `Expand` naming an earlier entry or no
  `Rows affected` with a count;
- the ledger is missing while migrations changed, or has no phase line.

Exit status: 0 with no error, 1 with errors, 2 when git cannot answer. Run it
in the pipeline on every pull request, on a checkout deep enough to hold the
merge base. `test-integrity`'s tamper check reads destructive SQL too: pass it
the same phase, `--db-phase production`.

A removed name is searched as a word, so a common one such as `name` matches
any use of that word: list the identifier the code actually used, such as
`userName`, and read each hit rather than renaming the entry to silence it.

## 7. Prohibitions

- Never assume the phase.
- Never drop, rename or retype in one step in production.
- Never edit an applied migration in production.
- Never run a destructive data change without the row count and a backup.
- Never leave an old name in the code after the ledger says it is removed.
- Never change a schema without a ledger entry in the same change.

## 8. Protocol

1. Read the phase from the ledger; if there is none, ask.
2. Answer the six review questions of section 2.
3. Apply the change under the phase's rules, sections 3 or 5.
4. Update seeds, fixtures, code and the class diagram.
5. Add the ledger entry.
6. Run the suite on a reset database, then the ledger check.
7. Put the check's output and the review's answers in the change's report.

## 9. Auto-critique

Score from 0 to 5: review answered with searches, phase rules followed, seeds
and code updated, ledger entry complete, the check run, the diagram updated.

Threshold: no axis below 3, average at least 4. Automatic failure: a check
error left in place, a destructive production step without its count, or a
phase assumed.

## 10. Interfaces

- Upstream: `database-design` for what the schema should be,
  `requirements-analysis` for the domain's vocabulary.
- Lateral: `database-operations` for every statement against a live database
  and the destructive protocol, `migration-engineering` when the change is a
  move between systems rather than an evolution, `test-integrity` whose tamper
  check reads the same phase.
- Downstream: `living-docs` for the class diagrams and the known issues,
  `release-readiness`, `project-continuity`.
