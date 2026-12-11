# Limitations register

The project's known issues, kept in one file the next engineer can find:
`docs/KNOWN_ISSUES.md` unless the project already has a place for them, in
which case that place wins and this format is adapted to it.

## Format

| Column | What goes in it |
|---|---|
| Id | `KI-NNN`, never reused |
| Kind | `defect` (wrong today), `limitation` (correct within stated bounds), `gap` (untested, untried) |
| Where | file and line, or the feature and its criterion |
| What | one sentence a reader can check |
| Reproduce | the command, the input or the test that shows it; `not reproduced` if it was reasoned, not observed |
| Impact | who is affected, and how badly |
| Decision | fix now, fix in a named change, accepted with the reason |
| Found by | mutation survivor, limitation question, tamper finding, review, incident |

## Example

```
| KI-001 | defect | src/bookings/service.ts:41 | two instances generate the same
booking id, and the second booking overwrites the first | two services, one
slot, one booking each: one row remains | silent loss of a booking under load
| fix in the next change | mutation survivor `--this.seq`, judged equivalent,
then reproduced |
```

## The four questions, asked of the code just written

1. Which input or load breaks it?
2. What does it assume that nothing enforces?
3. Which path has no test?
4. What fails first at a hundred times the data?

A real answer is a row. "Nothing" is an answer only for trivial code; for
anything else it means the questions were not asked.
