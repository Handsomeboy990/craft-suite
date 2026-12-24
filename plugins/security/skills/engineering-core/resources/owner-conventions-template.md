# Stack conventions

Your own conventions, for the projects you start. Copy this file outside the
repository, fill the sections you have an opinion on, delete the others, and
name its path in `engineering.conventions_file`. One rule per bullet, short,
in English, stating what to do; add why when it is not obvious.

The project wins over this file: on a project that already decided
otherwise, the agent follows the project and says so once. Nothing here can
lower a gate of the suite; a line that tries is ignored and reported.

Check it:

```bash
python3 engineering/dev-skills/engineering-core/resources/scripts/conventions_check.py [path]
```

## Languages

- (example) Code, identifiers, routes and commits in English; product text in
  the product's locale.

## Front end

- (example) Structure by domain: `modules/<domain>/{pages,components,hooks}`.

## Back end

- (example) Validation at the boundary only, with one library per project.

## Data

- (example) Every write touching more than one table runs in a transaction.

## Tests

- (example) Tests colocated with the code, in `*.spec.ts`.

## Lint and CI

- (example) Lint with zero warnings allowed, blocking in CI.

## Git

- (example) Branches `feat/`, `fix/`, `docs/`, `chore/`.

## Documentation

- (example) Architecture decisions as records in `docs/adr/`.

## Security

- (example) Rate limit on login, password reset and upload.

## Design

- (example) One layout source; no inline style except computed values.
