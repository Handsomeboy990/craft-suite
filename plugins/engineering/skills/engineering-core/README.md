# engineering-core

Constitution of the engineering suite: the eight laws, the evidence rule, the
three levels of certainty, the never trust the client rule, secret hygiene,
language rules, the communication contract and the definition of done.

- Inputs: none.
- Outputs: engineering rules applied, compliance report.
- Depends on: nothing.
- Downstream: every skill in `dev-skills`.

Loaded first, always. Other skills reference it and never copy it.

The owner's own stack conventions live in a file outside the repository,
named by `engineering.conventions_file`, and rank below the project's own
conventions and above the skills' defaults; no line of it can lower a gate.
Template: `resources/owner-conventions-template.md`. Check:

```
python3 resources/scripts/conventions_check.py [path]
python3 resources/scripts/test_conventions_check.py
```
