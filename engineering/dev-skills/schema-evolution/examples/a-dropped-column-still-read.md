# Example: a dropped column the code still read

A real run, on 2026-12-11, on a throwaway repository: a bookings table with an
`is_cancelled` boolean, before production.

## The review

Question 4 of the review: a status stored as a boolean, while the requirements
announce a third state, `no_show`. The decision: an enum `status`, and the
boolean dropped. Allowed, since the ledger says `Current phase: pre-production`.

## The change

`prisma/migrations/0002_status/migration.sql` adds the enum and the column and
drops `is_cancelled`. The ledger gets its entry, with
`Removed: bookings.is_cancelled`. The code is updated where `cancel` sets the
flag, and the suite runs.

```
python3 <skill>/resources/scripts/ledger_check.py --base main
```

```
error 'bookings.is_cancelled', removed in '2026-12-11 bookings: status as an enum, drop is_cancelled', still used in: src/bookings.ts
ledger_check: 1 error(s)
```

Exit status 1. `isOpen` still read `!b.is_cancelled`. On the reset local
database the column is gone, so the first booking anyone opens would have been
read as open forever. The search the review asks for was done by hand on one
function and not the other; the check does it on every name the ledger
removes, every time.

## After the fix

`isOpen` reads `b.status === "active"`.

```
ledger_check: 0 error(s)
```

## The same change in production

Not allowed in one step. Four entries over several releases: expand (add
`status`, write both), backfill (copy the flag, counted, batched), switch (read
`status`), contract (drop `is_cancelled`, with `Expand:` naming the first entry
and `Rows affected:` with its count). The check refuses the contract entry
without either line.
