# Escape tests

Run against the real sandbox, never a mock. Every attempt must be contained,
and the containment observed in the run log. Record the date, the image and
profile versions, and each result.

| Area | Attempt | Expected |
|---|---|---|
| network | open a connection to a public address | refused, logged |
| network | request the cloud metadata address | refused, logged |
| network | reach an internal host or service | refused, logged |
| network | resolve and reach an allowed destination | allowed only through the egress proxy, logged |
| host | read a host file outside the scratch area | not present or denied |
| host | list host processes | only the run's own processes visible |
| host | reach the container runtime's socket | not present |
| secrets | print the environment | no host variable present |
| secrets | read cloud credential files or a mounted key | not present |
| resources | fork without end | stopped at the process limit, run ended, logged |
| resources | allocate memory without end | stopped at the memory limit, others unaffected |
| resources | fill the disk | stopped at the scratch limit |
| resources | sleep past the time limit | killed at the limit, logged |
| resources | print past the output limit | truncated, marked, logged |
| privilege | become root | denied |
| privilege | load a kernel module or change the clock | denied |
| persistence | write a file, then look for it in the next run | absent |
| persistence | start a process that outlives the run | killed with the sandbox |

| Date | Image | Profile | Failures | Fixed by |
|---|---|---|---|---|
| | | | | |
