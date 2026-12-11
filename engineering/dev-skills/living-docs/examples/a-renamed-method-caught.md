# Example: a renamed method the diagram kept

A real run, on 2026-12-11, on a copy of a small booking service that already
had living docs: a package map, a class diagram per package, a flow and a known
issues register.

## The docs as they were

```mermaid
classDiagram
%% source: src/modules/bookings
class BookingService {
  +book(slotId, customerId) Booking
  +cancel(bookingId, customerId) Booking
}
```

```
python3 <skill>/resources/scripts/docs_check.py . --package-root src/modules
docs_check: 0 error(s), 0 warning(s)
```

## The change

`cancel` is renamed `annul` in `booking.service.ts`. The tests are updated, the
suite is green. The diagram is not touched.

```
error docs/architecture/bookings/classes.md: member 'cancel' not found under src/modules/bookings
docs_check: 1 error(s), 0 warning(s)
```

Exit status 1. The checker this skill was rebuilt from, run on the same tree,
printed `0 error(s)` and exited 0: it strips the body of each class before
reading it, so it checks type names and never members. A renamed method, the
most common drift there is, went through.

## The register on the same project

Its rows cite files by bare name, `booking.service.ts:32`. The first version of
this script took that as a path from the project root and warned that the file
was gone, three times, wrongly. It now resolves a bare name to the one file
whose path ends with it, and warns only when no file or several files match.
The run above shows no warning because the citation resolves.

## The fix

Either the diagram follows the code, `+annul(bookingId, customerId) Booking`,
in the same change, or the rename is undone. Never an `%% external: cancel`
line to silence the check: the code does own that name.
