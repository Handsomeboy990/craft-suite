# Schema ledger

The project's record of every schema change, newest last, and the source of
truth for its phase. `ledger_check.py` reads the lines below; their names
matter, their order does not.

```
# Schema ledger

Current phase: pre-production

## <date> <area>: <the change in a few words>
Phase: pre-production | production
Change: what was added, changed, removed
Why: the feature or the review answer that made it necessary
Migration: <path of the migration file or folder>, <another>
Removed: <table.column or name the code must no longer use>, <another>
Code updated: <where>; the removed names searched, none left
Data: local reset | rows backfilled, how | no real data
```

A contract step in production adds two lines:

```
Expand: <the heading of the expand entry it ends>
Rows affected: <the count, and when it was counted>
```

The change of phase is an entry of its own:

```
## <date> phase: production
Phase: production
Change: first production deployment; schema squashed to a baseline
Approved by: <who>
```

## Example

```
## 2026-12-11 bookings: status as an enum, drop is_cancelled
Phase: pre-production
Change: bookings.status (enum active, cancelled, no_show) added;
        bookings.is_cancelled removed
Why: a third state is coming (no_show); a boolean per state would drift
Migration: prisma/migrations/0002_status
Removed: bookings.is_cancelled
Code updated: src/bookings.ts; is_cancelled searched, none left
Data: local reset, no real data
```
