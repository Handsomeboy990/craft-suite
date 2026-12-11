# Control Center

An optional local dashboard for the suite. It reads the session data, installed
skills, agents and configuration that already exist on the machine, and shows
them: usage, tokens, models, tools, skills, projects and system health.

It is optional. Every skill works without it, and nothing about installing,
configuring or using a skill depends on it.

## Design constraints

The repository's premise is that it has no dependencies: Markdown and shell. The
Control Center holds to that.

- Zero dependency. Python 3 standard library and one HTML file. No `pip install`,
  no `npm install`, no build step, no lockfile, no `node_modules`.
- Local first. The server binds to `127.0.0.1` only, never to a public
  interface. It opens no outbound connection.
- Honest. Every figure is read from local files. Token counts are the real usage
  figures recorded in the transcripts. A metric that cannot be established is
  shown as unavailable, never invented.

## Running it

```bash
bash install.sh --control-center
```

It finds a free port in a dedicated range starting at 7317, chosen to avoid the
common development ports (3000, 5173, 8000, 8080 and the like), prints the URL,
and opens the browser. Stop it with Ctrl-C.

```bash
bash install.sh --control-center --no-browser     # do not open a browser
bash install.sh --control-center --port 7400       # request a specific port
```

A port is never assumed free; the binding is attempted, and the next free port
in the range is used if the first is taken.

## The terminal report

For the same figures without a browser:

```bash
bash install.sh --report                  # a text summary
python3 control-center/reader.py --json   # the full data as JSON
```

## Sections

| Tab | Purpose |
|---|---|
| Dashboard | the four token components, sessions, cache reuse |
| Sessions | a filterable, searchable table; a row opens a detail view with per-session evidence and optimization findings |
| Analytics | fresh input, output and messages per day, with a date range |
| Optimization | the Token Optimization Advisor: findings ranked by tokens at stake, recurring patterns, per-session findings and the methodology |
| Usage | tool calls and explicit skill invocations |
| Projects | work tokens grouped by project |
| Skills | installed skills by category, and the agents |
| Agents | agent-dispatch telemetry: how often a subagent was dispatched and under which model, from the transcripts, with a measured zero when the layer was not exercised |
| System health | what the Control Center can see on this machine |
| Privacy | what is read, and what the tool keeps (nothing of its own) |

## Token accounting

Consumption is counted in tokens, never in a currency: no price table is read
or kept. For each period the interface offers, the last 7, 30 and 90 days and
all recorded time, the reader gives the four token kinds and the work tokens in
total, by project, by model, by agent and by day, each with its share of the
work; the subagents' share; and the heaviest sessions that ended in the period.
The terminal report prints the last 30 days of it.

Work tokens, fresh input plus output, rank everything. Cache writes and reads
are shown beside them and never added in, so a long session is not ranked
first merely for rereading its own cache. Every breakdown sums to the period's
totals. A record with no date counts in all time only, and the number of such
messages is shown. The detail is in `control-center/README.md`; the redesign
these figures serve is phase 13 of `docs/ROADMAP.md`.

## The Token Optimization Advisor

The advisor turns real session evidence into concrete, evidence-based
opportunities to reduce token consumption. It is a separate, pure module
(`advisor.py`) so it is testable in isolation and holds no user-facing prose.

It never invents a finding. Every finding is backed by counts that appear in the
transcripts, each detection has a documented threshold below which nothing is
raised, and a session with no qualifying signal produces no findings. Findings describe what was observed and what could reduce
repetition; they never assert that a pattern caused waste.

There is no score any more: a number out of 100 hid where the tokens went.
Each finding carries what is at stake, in tokens, with its measure and its
basis:

| Measure | Basis | For |
|---|---|---|
| output tokens of the large generations | measured | large outputs |
| tokens written to the cache | measured | low context reuse |
| output tokens of the session's subagents | measured | dispatch patterns |
| characters re-read, re-returned or re-written beyond the first time, divided by four | estimated | repeated exploration, repeated commands, edit churn |
| work tokens of the session, or of every session a pattern spans | upper bound | broad scope, a project re-explored, older data with no sizes |

The reader records only the size of a tool result, never its text. Findings and
patterns are ranked by basis, then by tokens: an upper bound says where a
pattern happened, not what it cost, so it never outranks a measured or
estimated cost. Each finding also names the action that addresses it and the
skill that holds the method, such as `token-optimization`, `task-complexity`,
`model-routing` or `codebase-mapping`. The command line prints the patterns
in `--report`.

The current page still has a place for the score, which now reads as not
available; the page that replaces it is step 4 of the redesign, phase 13 of
`docs/ROADMAP.md`.

## Reports and export

Reports are generated in the browser from the loaded data, with no server-side
file writing. HTML, JSON, CSV and PDF are supported; PDF uses the browser's own
print dialog on a print-styled report, so it is a genuine PDF with no external
dependency. Each report states its period, sources, metrics, limitations and a
privacy note, and contains aggregate statistics only, never raw transcript
content.

## Language and theme

English and French, switched live and remembered per browser, English as the
fallback. The theme follows the system by default and can be toggled to an
explicit light or dark, also remembered. Both are stored only in the browser.

Architecture, data flow, the advisor detection table and the extension points for
future telemetry: `docs/control-center-evolution.md`.

## What it reads, and how honestly

| Source | Produces | Honesty |
|---|---|---|
| session transcripts | sessions, tokens, models, tools, skill invocations, per-project and per-day breakdowns | real recorded figures; a transcript with no assistant records contributes zero, which is the truth |
| subagent transcripts and their meta files | the agents' share of the consumption, the model each agent really ran on, its agent type | real recorded figures; only the agent type and the requested model are read from a meta file, never its description; a transcript with no usable meta is counted as unattributed |
| the suite's repository, when found | the skills and agents the suite holds, compared with the installation | read from the repository's own trees; absent, no comparison is shown |
| the skills directory | installed skills by category | a directory listing, not an assumption |
| the agents directory | installed agents | the same |
| the configuration file | the non-secret fields, for display | credential-shaped keys are dropped as defence in depth, though the file holds no secret by contract |

Token counts include cache reads and cache creation where the runtime recorded
them, labelled as such. Skill-invocation counts are explicit `Skill`-tool calls
only; a skill used implicitly is not counted, and the page says so rather than
guessing at it.

## Privacy

- The server binds to loopback and never to a public interface.
- It reads the transcripts and configuration and keeps no separate store of its
  own, so there is nothing of its own to leak or to clear. The Privacy tab states
  this and, when asked to clear analytics, explains that it holds none and points
  at the transcript files the user can delete themselves.
- The configuration reader never emits a credential.

## Files

```
control-center/
  server.py    stdlib HTTP server, loopback only, free-port detection
  reader.py    reads transcripts, installed skills and agents, configuration
  app.html     the single self-contained page, inline CSS and hand-authored SVG
  README.md    usage, options, privacy
```

## Requirements

Python 3.8 or later, present on most systems. No other dependency, and no network
access.
