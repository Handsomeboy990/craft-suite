# Control Center

[Version française](control-center.fr.md)

An optional local dashboard for the suite. It reads the session data, installed
skills, agents and configuration that already exist on the machine, and shows
them around four decisions: where the tokens went, which models served the
work, how the installation compares with the repository, and what each
project took.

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

## Screens

| Screen | Purpose |
|---|---|
| Consumption | reduce consumption: tokens by kind, the subagents' share, work per day, by project and agent, findings ranked by tokens at stake with their action, the heaviest sessions |
| Models | choose models: real models per session and agent, tier conformance against `agent-tiers.md`, the same agent's work per dispatch on each model |
| Suite | clean the suite: the installation against the repository, the inventory with origin, state and use, what was not used in 90 days, and the session learning counts: incidents not reviewed, who was in charge, weekly metrics, rules due |
| Projects | follow projects: last work, sessions, active days, work, agents' share, a project's days and findings |
| Sources and privacy | what each figure is read from, the measures, and the privacy statement |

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
raised, and a session with no qualifying signal produces no findings. Findings
describe what was observed and what could reduce repetition; they never assert
that a pattern caused waste.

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

Every screen reads the period chosen in the header, 7, 30 or 90 days or all
recorded time, except where a panel says it covers all time. The page is in
English and French, light and dark, and every chart has a table twin.

## Reports and export

Two exports, generated in the browser from the loaded data, with no
server-side file writing: **Export report** writes a Markdown report of the
chosen period (consumption by kind, the findings ranked by tokens at stake
with their action, tier conformance, the installation against the
repository), and **Export data** writes the full data as JSON. Both hold
aggregate figures only, never transcript content.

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
| the configuration file | the non-secret fields, for display, and `model_routing.strongest` for tier conformance | credential-shaped keys are dropped as defence in depth, though the file holds no secret by contract |
| `model-routing`'s `agent-tiers.md` | each agent's tier rule, for tier conformance | read from the repository, or the installed copy; only floor rules are judged |
| tool results in the transcripts | the size of what a re-read file or a repeated command returned | the length only, never the text |
| the session learning summary, `summary.json` | incidents not reviewed by kind and by who was in charge, weekly metrics, rules due | counts only, each key type-checked; the incidents, which quote what was typed, are never read |

Token counts include cache reads and cache creation where the runtime recorded
them, labelled as such. Skill-invocation counts are explicit `Skill`-tool calls
only; a skill used implicitly is not counted, and the page says so rather than
guessing at it.

## Privacy

- The server binds to loopback and never to a public interface.
- It reads the transcripts and configuration and keeps no separate store of its
  own, so there is nothing of its own to leak or to clear. The Sources and
  privacy screen states this and, when asked to clear derived data, explains
  that it holds none and names the transcript folder the user can clear
  themselves.
- The configuration reader never emits a credential.

## Files

```
control-center/
  server.py        stdlib HTTP server, loopback only, free-port detection
  reader.py        reads transcripts, installed skills and agents, the
                   repository and the configuration; token accounting,
                   inventory, tier conformance; the terminal report
  advisor.py       pure analysis: findings with tokens at stake
  learning.py      session learning: incidents from the transcripts, no model
  app.html         the single self-contained page, inline CSS and SVG
  test_reader.py   reader tests, plain assertions
  test_advisor.py  advisor tests, plain assertions
  test_learning.py session learning tests, plain assertions
  README.md        usage, options, privacy
```

## Requirements

Python 3.8 or later, present on most systems. No other dependency, and no network
access.
