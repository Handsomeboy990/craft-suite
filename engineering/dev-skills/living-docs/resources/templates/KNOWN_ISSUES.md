# Known issues

Open and fixed, never deleted. Format and the four questions that fill it:
`test-integrity/resources/limitations-register.md`.

| Id | Kind | Where | What | Reproduce | Impact | Decision | Found by |
|---|---|---|---|---|---|---|---|
| KI-001 | defect | `src/modules/bookings/service.ts:41` | two instances generate the same booking id | two services, one slot, one booking each | a booking silently lost | fix in the next change | mutation survivor |
