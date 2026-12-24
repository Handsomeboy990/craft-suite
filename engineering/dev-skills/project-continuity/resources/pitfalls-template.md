# Pitfalls

Mistakes already made on this repository that cost time. Read before
changing anything; add a row in the session a mistake cost a retry, a revert
or a redone step; remove a row in the commit that removes its cause.

| Pitfall | What happened, and when | Do instead |
|---|---|---|
| (example) A refused commit leaves files staged | 2026-11-03: the commit-msg hook refused a commit; the next one carried both changes under the wrong message | Check `git diff --cached --stat` after a refusal |
| (example) The dev server is reused by the browser tests | 2026-11-20: a stale build was tested for an hour | Stop the server you started; check the port before a run |

Removed:

| Pitfall | Removed by |
|---|---|
| (example) The seed script truncated the users table | 2026-12-01, the seed now refuses a non-empty database |
