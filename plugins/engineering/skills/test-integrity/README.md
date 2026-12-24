# test-integrity

Makes tests hard to game when the agent that wrote the code also writes the
tests. Tests come from the acceptance criteria before the code, the red run is
kept, every production scenario is tested or rejected in writing, mutation runs
on the touched files and every survivor is a finding, the code's limits are
written down, and a tamper check reads the change for the ways a suite is made
easier to pass.

- Inputs: the change, its acceptance criteria, the project's test setup, the
  branch it merges into.
- Outputs: criteria-to-test map, red and green runs, scenario matrix, mutation
  survivors, tamper report, limitations register.
- Depends on: engineering-core, testing-quality.
- Lateral: code-review-protocol, adversarial-review, database-operations.
- Downstream: test-reporting, release-readiness, project-continuity.

Three scripts, `python3` and `git` only, in `resources/scripts/`; the third,
`blind_guard.py`, is the hook that keeps `test-author` blind to the
implementation:

```
python3 resources/scripts/tamper_check.py --base main
python3 resources/scripts/mutation_survivors.py reports/mutation/mutation.json
python3 resources/scripts/test_scripts.py
python3 resources/scripts/test_blind_guard.py
```

The last line runs the scripts' own tests, so an installed copy can prove
itself. Each test was checked by planting the fault it guards against.

Rebuilt from the review of Forge, a build pipeline its author made on a
snapshot of this suite, reused with that author's agreement. The tamper check
here diffs from the merge base, reads Go, Rust and JUnit skips, catches a value
assertion swapped for an existence one, a test command made unable to fail and
a pipeline step allowed to fail, and takes justifications that must carry a
reason. The mutation guide was rerun on current versions, which showed that
mutmut 3 renamed the configuration keys the older guide used.
