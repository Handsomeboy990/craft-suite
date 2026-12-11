# living-docs

Keeps a project's architecture readable by someone who never saw it built: a
package map, one class diagram per package, a sequence diagram per flow that
matters and a known issues register, in the repository, updated in the change
that alters the code. A script checks them against the code and fails on
drift.

- Inputs: the change and its file list, the project's packages, the register.
- Outputs: package map, class diagrams, sequence diagrams, known issues
  register, the check's report.
- Depends on: engineering-core, technical-documentation.
- Lateral: test-integrity, decision-records, code-review-protocol.
- Downstream: project-continuity, client-handover.

```
python3 resources/scripts/docs_check.py . --package-root src/modules
python3 resources/scripts/test_docs_check.py
```

Rebuilt from the review of Forge, with its author's agreement. This checker
reads members inside class bodies, which the original skipped, so a renamed
method fails here and passed there; it reads the register's own header rather
than a fixed column count, follows `path:line` citations, bare names included,
warns when a diagram is older than its source in git, and takes its settings
as options rather than from a tool's own config file. Each of its 22 tests was
checked by planting the fault it guards against.
