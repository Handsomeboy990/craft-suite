# schema-evolution

Keeps a database schema fit for the features actually built: a draft reviewed
after every feature before production, expand and contract only after it, and
a schema ledger that records every change and holds the project's phase. A
script checks the ledger against each change.

- Inputs: the schema, the migrations, the feature's queries, the ledger.
- Outputs: the schema review, the migrations, the ledger entry, the check's
  report.
- Depends on: engineering-core, database-design.
- Lateral: database-operations, migration-engineering, test-integrity.
- Downstream: living-docs, release-readiness, project-continuity.

```
python3 resources/scripts/ledger_check.py --base main
python3 resources/scripts/test_ledger_check.py
```

Rebuilt from the review of Forge, with its author's agreement. The original
relied on instructions alone: search for the old name, write a ledger entry.
Here a script holds them: every migration in the change is cited by an entry,
every name an entry removes is gone from the code, and in production no
applied migration is edited and no destructive step lands without the expand
entry it ends and its row count. The phase lives in the ledger, in the
project, rather than in a tool's own config file. Each of the 16 tests was
checked by planting the fault it guards against.
