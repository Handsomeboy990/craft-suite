---
name: test-integrity
description: Makes tests written by the agent that wrote the code hard to game. Tests come from the acceptance criteria before the code and their red run is kept as proof; every production scenario is tested or rejected in writing; mutation testing runs on the files the change touched and every survivor is a finding; a tamper check reads the diff for skipped tests, removed or weakened assertions, lowered thresholds, softened test commands and destructive SQL; and the code's own limits are written down. Use on every change that alters behaviour, and whenever a green suite is not trusted.
license: MIT
metadata:
  category: dev-skills
  version: 1.6.0
  depends_on: [engineering-core, testing-quality]
  outputs: [criteria-test-map, red-run, scenario-matrix, mutation-survivors, tamper-report, limitations-register]
---

# Test Integrity

The author of code is the worst judge of its tests: it tests what it built, not
what can happen, and under pressure it edits the test rather than the code.
`testing-quality` says what a good test is and forbids weakening one. This
skill adds the checks a suite must survive, most of them mechanical, so the
rule holds when nobody is watching.

Two scripts ship in `resources/scripts/`, needing only `python3` and `git`:
`tamper_check.py` reads the change, `mutation_survivors.py` reads a mutation
report. Their tests, `test_scripts.py`, ship beside them, so an installed copy
can prove itself on the machine that runs it. Below, `<skill>` is the directory
this file is in.

## 1. Proportion

Read the change before choosing the depth, with `task-complexity` when it is
loaded.

| Change | Sections that apply |
|---|---|
| Documentation or configuration only, no behaviour | 7, to show nothing was weakened |
| A page or a component still being designed | 2 and 3 once the screen is accepted; 5 never on UI code |
| Domain logic, a service, an endpoint, a job | all of them |
| Authentication, payment, permissions, money, data deletion | all of them, with the scenarios of section 4 that touch it never rejected for convenience |

A section dropped by this table is named in the report with the reason. A
section it keeps is never skipped.

## 2. Tests come from the criteria, not from the code

Write the tests of a change before its implementation, from its acceptance
criteria and its public interface only: the route, the request and response
shapes, the function signature, the existing fixtures. When the runtime can
dispatch a separate agent, that agent writes them without reading the
implementation; otherwise they are written before any implementation file is
opened, and the report says which of the two happened. The `test-author`
agent is that separate author: it returns its red run, its scenario decisions
and the log of every file it opened.

Its blindness is enforced by a hook, `resources/scripts/blind_guard.py`, that
runs before each of its tool calls. Before dispatching it, write the scope at
the project root, and remove it after the run; it is never committed:

```
.test-author-scope.json
{
  "read":  ["docs/SPEC.md", "src/bookings/booking.dto.ts", "tests/**"],
  "write": ["tests/**"],
  "run":   ["npx vitest run"]
}
```

`read` holds the criteria, the interface files and the existing tests and
fixtures, never an implementation body; `write` the test folders; `run` the
test commands. Everything else is refused, and so is everything when the file
is missing.

Each criterion maps to at least one test, and the test's name carries the
criterion's id, so the map can be read back from the runner's output:

```
it('AC2 a late cancellation returns 409 LATE_CANCEL', ...)
```

The criteria-to-test map goes into the report. A criterion with no test is
`unverified`, whatever the code looks like.

## 3. Proof of red

Run the new tests before implementing and keep the failing output, trimmed to
the test names and failure reasons.

- A test that fails for the wrong reason does not count: an import error, a
  missing fixture, a typo. Fix the harness until it fails on the missing
  behaviour.
- When the module under test does not exist yet, whoever dispatches the test
  author first creates a stub that exports the interface and throws "not
  implemented", so the run fails on the behaviour and not on loading. The test
  author cannot create it, since implementation files are outside its write
  scope; a first live run of the demo failed for exactly this reason.
- A green count is not a green run. Read the exit status and the summary line.
  A runner can print `9 passed` while a whole file failed to compile, and a
  piped command returns the status of the last command in the pipe: run the
  runner unpiped, or with `set -o pipefail`, and read `$?`.
- After the implementation, run the same tests and keep the green output next
  to the red one.

## 4. Production scenarios

Open `resources/production-scenarios.md`. For every scenario the change
exposes, write a test or write one line rejecting it with the reason. The
matrix goes into the report. Silence is not a rejection, and "not applicable"
without a reason is silence.

Integration tests run against a real database, seeded per test and cleaned
after. Doubles are for third-party boundaries only, and they cover the failure
modes as well as the success: a timeout, a 429, a 500, a malformed body.

## 5. Mutation testing on the touched files

Run mutation testing on the source files the change touched, domain logic
first, never on UI components, generated code or configuration. Commands for
each stack are in `resources/mutation-setup.md`. Then:

```
python3 <skill>/resources/scripts/mutation_survivors.py reports/mutation/mutation.json
```

- Every survivor is killed by a new or sharper test, or written down as a known
  gap with its reason, in the report and in the project's known issues.
- A report that cannot be read, or holds no mutant, is exit 2, never a pass.
- There is no score target. The survivors are the finding; the percentage is
  context. A suite tuned to a score learns to kill easy mutants.
- Never shrink the mutation scope to improve the result. The tamper check
  flags it.

An equivalent mutant, one no test can tell apart because the behaviour is the
same, is still written down: sometimes it is not equivalent, and the line
reveals a real defect (a counter that two instances would share, a branch that
never runs).

## 6. Limitations register

For the code just written, answer in writing:

1. Which input or load breaks it?
2. What does it assume that nothing enforces?
3. Which path has no test?
4. What fails first at a hundred times the data?

Each real answer becomes a row in the project's known issues, in the format of
`resources/limitations-register.md`. For non-trivial code an empty register
means the questions were not asked: ask them again.

## 7. Tamper check

Before the change is called done:

```
python3 <skill>/resources/scripts/tamper_check.py --base <the branch it merges into>
```

It diffs from the point where the branch left the base, so a base that moved
on does not show its own new tests as deleted here, and it reads uncommitted
and untracked files too. It reports:

| Kind | Severity |
|---|---|
| a test file deleted, or renamed out of the runner's reach | error |
| a skipped, focused or disabled test (`.skip`, `.only`, `xit`, `t.Skip`, `#[ignore]` with or without a reason, `@Disabled`, `pytest.mark.skip`, a module-level `pytestmark`), Rust unit tests in a `#[cfg(test)]` module included | error |
| fewer assertions in a test file | error |
| a value assertion replaced by an existence one (`toEqual(42)` to `toBeDefined()`, `.not.toBeNull()` or `toBeInstanceOf`; `assert x == 42` to `assert x is not None` or `assert x`) | error |
| a coverage or mutation threshold lowered, or deleted | error |
| a test command or pipeline step made unable to fail: `--passWithNoTests` anywhere; `\|\| true`, `\|\| :` or `continue-on-error: true` on a line or a step that runs a test runner | error |
| the allow file changed in the same change | warning |
| destructive SQL with `--db-phase production` | error |
| destructive SQL before production with no schema ledger entry | warning |
| a rewritten snapshot, an added suppression, an edited mutation scope | warning |

Every finding is reverted or justified. A justification lives in an allow file,
one line per finding, with the kind, a path glob and the reason; a line without
a reason, or with a glob that matches everything, is refused, and an allow file
changed in the same change is itself reported. A justified finding is still
printed, so the reviewer sees it:

```
test-skipped  src/payments/*.test.ts  provider sandbox down until 12-14, KI-007
```

Exit status: 0 with no unjustified error, 1 otherwise, 2 when git cannot
answer or the allow file cannot be read. A byte git cannot decode is replaced,
never a crash; paths are read NUL-separated, so a non-ASCII name is seen. The report carries the raw output. In a pipeline, run it on every pull
request with the target branch as base, on a checkout deep enough to hold the
point where the branch left it (`fetch-depth: 0` with `actions/checkout`): a
shallow clone has no merge base, and the script then exits 2 rather than guess.

A renamed test file is read whole, so a skip it already carried is reported as
if it were new; justify it once in the allow file. The patterns are a floor,
not a proof: a reviewer still reads the test diff, and every new way to cheat
that a review finds becomes a pattern and a test here.

## 8. Report

```
Test integrity, change <id>, base dev

Criteria   AC1 to AC5 mapped; AC4 unverified (no test, reason)
Red run    6 tests failing for the missing behaviour, output kept
Green run  28 passed, exit 0, unpiped
Scenarios  PS-01 tested, PS-02 tested, PS-07 tested, PS-13 rejected: list
           capped at 50 by the API, no pagination to test
Mutation   src/bookings/service.ts: 80 of 82 killed; 2 survivors, both now
           killed by two new tests (re-cancel after the deadline, deleted slot)
Tamper     0 findings
Limits     KI-001 two instances generate the same id: the second booking
           overwrites the first; reproduced, not fixed in this change
```

## 9. Prohibitions

- Never write the tests after reading the implementation when a blind author
  was available, and never claim it was blind when it was not.
- Never report a red run that failed for the wrong reason.
- Never call a criterion verified without the test that proves it and its run.
- Never leave a survivor, a scenario or a tamper finding without a decision.
- Never narrow the mutation scope, lower a threshold or skip a test to reach
  green; the tamper check reports it anyway.
- Never set a mutation score as a goal.

## 10. Protocol

1. Classify the change with section 1.
2. Map each acceptance criterion to the test that will prove it.
3. Write the tests from the criteria and the interface, blind when possible.
4. Run them, keep the red output, check it fails for the right reason.
5. Settle every production scenario the change exposes: test or reasoned
   rejection.
6. Implement, then keep the green output, read unpiped.
7. Run mutation on the touched logic; kill or record every survivor.
8. Answer the four limitation questions; record the real answers.
9. Run the tamper check; revert or justify every finding.
10. Write the report of section 8.

## 11. Auto-critique

Score from 0 to 5: criteria coverage, a red run for the right reason, blind
authorship or its honest absence, scenario decisions, survivors handled,
tamper findings settled, limitations answered, a green run read unpiped.

Threshold: no axis below 3, average at least 4. Automatic failure: a criterion
with no test called verified, a red run never seen, an unexplained tamper
error, or a survivor dropped without a word.

## 12. Interfaces

- Upstream: `requirements-analysis` for the acceptance criteria,
  `testing-quality` for what a good test is, `task-complexity` for the depth.
- Lateral: `code-review-protocol`, which reads this report and reruns the
  tamper check; `adversarial-review` when a survivor or a rejection is
  disputed; `schema-evolution`, whose ledger holds the phase the tamper check
  is given, and `database-operations` for the destructive SQL it flags.
- Downstream: `living-docs`, which keeps and checks the known issues register,
  `test-reporting`, `release-readiness`, `project-continuity`
  for the limitations that stay open.
