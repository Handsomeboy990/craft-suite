# Packages

One row per package: a folder with one responsibility and a public surface.

| Package | Path | Responsibility | Depends on | Used by |
|---|---|---|---|---|
| `bookings` | `src/modules/bookings` | book and cancel a slot | `payments` | `api` |
| `payments` | `src/modules/payments` | charge and refund | none | `bookings` |

```mermaid
flowchart LR
  api --> bookings
  bookings --> payments
```

A cycle between packages is a known issue, not a detail of this drawing.
