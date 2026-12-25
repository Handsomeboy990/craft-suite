# n8n production checklist

Each line is checked on the running instance, with the evidence noted.
Product facts are re-read in the n8n documentation for the running version.

| # | Check | Evidence |
|---|---|---|
| 1 | the intended use is permitted by the licence, recorded with the licence text's date | licence check record |
| 2 | Postgres, not SQLite, for the instance's data | the database configuration |
| 3 | the encryption key is set explicitly, held in the secret manager, and backed up | the secret's location and the backup |
| 4 | the database and key restore on a clean instance, credentials readable | the restore test, dated |
| 5 | TLS in front; the webhook URL is the external address | a request to a test webhook over HTTPS |
| 6 | the editor is not reachable without authentication | an unauthenticated request refused |
| 7 | one account per person, least role; the public API off unless used | the user list and the API setting |
| 8 | in queue mode, Redis reachable, workers running, the key set on every worker | worker logs, a queued test execution |
| 9 | execution data retention set deliberately | the retention setting and why |
| 10 | every production workflow has an error workflow and a named owner | the settings of each workflow |
| 11 | the error workflow alerts the owner on an automatic failure | an alert received from a forced failure |
| 12 | every production workflow exists as a file in the repository, matching the instance | export compared with the repository |
| 13 | no secret in any workflow file | a secret scan of the exported files |
| 14 | community nodes listed, pinned and reviewed | the dependency review |
| 15 | the last upgrade followed its release notes, with a backup and a development run first | the upgrade record |
