# Mutation setup

Run on the files a change touched, domain logic first. Check the installed
version before trusting a command here: the tools change their configuration
between major versions, and an outdated key is ignored with a warning rather
than refused.

Every command below was run on 2026-12-11, on Node 24.22 and Python 3.12, on a
throwaway project with one fee rule and two weak tests.

## TypeScript and JavaScript: StrykerJS

Verified with `@stryker-mutator/core` 10.1.1, `@stryker-mutator/vitest-runner`,
Vitest 3.2.7 and TypeScript 5.

```
npm i -D @stryker-mutator/core @stryker-mutator/vitest-runner
npx stryker --version
```

For Jest, the runner is `@stryker-mutator/jest-runner` and `testRunner` is
`jest`; this was not run here.

`stryker.config.json`:

```json
{
  "testRunner": "vitest",
  "reporters": ["clear-text", "json"],
  "jsonReporter": { "fileName": "reports/mutation/mutation.json" },
  "coverageAnalysis": "perTest"
}
```

On the touched files only, then the survivors:

```
npx stryker run --mutate "src/price.ts"
python3 <skill>/resources/scripts/mutation_survivors.py reports/mutation/mutation.json
```

Observed: with two green tests, 4 of 10 mutants killed; `price / 0.5` survived
because the test asserted `toBeGreaterThan(0)`. Five tests written from the
survivors killed all 10.

Known traps:

- An error code passed to an exception survives as a string mutant unless a
  test asserts the code, not only the exception class.
- Stryker 9 failed with TypeScript 7 (`ts.parseConfigFileTextToJson is not a
  function`), reported by the Forge review; TypeScript 5 avoids it. Not
  reproduced here on Stryker 10.

## Python: mutmut

Verified with mutmut 3.10.0 and pytest.

```
pip install mutmut pytest
mutmut --version
```

`pyproject.toml`:

```toml
[tool.pytest.ini_options]
pythonpath = ["src"]

[tool.mutmut]
source_paths = ["src/fees/"]
```

mutmut 3 renamed its keys: `paths_to_mutate` is now `source_paths`, and
`tests_dir` is replaced by `pytest_add_cli_args_test_selection`. The old keys
still run, with a deprecation warning, so a guide written for mutmut 2 looks
right and is not.

```
mutmut run
mutmut results --all true > mutmut-results.txt
python3 <skill>/resources/scripts/mutation_survivors.py --mutmut mutmut-results.txt
mutmut show <mutant name>
```

Observed: with two weak tests, 2 of 8 killed.

## Other stacks

PIT for the JVM, cargo-mutants for Rust and go-mutesting for Go exist and are
not documented here, because they were not run. Use the tool's own
documentation, run it once on a small piece first, and add the verified
commands to this page.

## Cost

Mutation is slow, about one test run per mutant. Scope it to the logic the
change touched, skip generated code, data transfer objects and configuration,
and run the whole project only before a release.
