# Control Center

An optional local dashboard for the suite. It reads the session data, skills,
agents and configuration that already exist on your machine, and shows them:
usage, tokens, models, tools, skills, projects and system health.

It is optional. Every skill works without it. Nothing here is required to
install, configure or use a single skill.

## What it is, and is not

- Zero dependency. Python 3 standard library and one HTML file. No `pip install`,
  no `npm install`, no build step, no lockfile, no `node_modules`.
- Local first. The server binds to `127.0.0.1` only. Nothing it shows leaves the
  machine. It opens no outbound connection.
- Honest. Every figure is read from local files. Token counts are the real usage
  figures recorded in your transcripts. When a metric cannot be established, it
  is shown as unavailable, never invented.

## Running it

```bash
bash install.sh --control-center
```

It finds a free port in a dedicated range (7317 upward, chosen to avoid the
usual development ports), prints the URL, and opens your browser. Stop it with
Ctrl-C.

Options:

```bash
bash install.sh --control-center --no-browser     # do not open a browser
bash install.sh --control-center --port 7400      # ask for a specific port
```

If the requested port is taken, the next free one in the range is used and the
chosen port is printed. A port is never assumed free; the binding is attempted.

Run it directly without the installer, from inside the repository:

```bash
python3 control-center/server.py --no-browser
```

## The command-line report

For the same data without a browser:

```bash
bash install.sh --report            # a text summary
python3 control-center/reader.py --json   # the full data as JSON
```

## What it shows

| Screen | Source | What it answers |
|---|---|---|
| Consumption | transcripts | where the tokens went in the period: work, fresh input, output and cache, the subagents' share, work per day, by project and agent, the findings ranked by tokens at stake with their action, the heaviest sessions |
| Models | transcripts, `agent-tiers.md` | which model served each session and agent, dispatches by agent with their real and requested models, tier conformance, the same agent's work per dispatch on each model |
| Suite | skills and agents directories, the repository | the installation against the repository, the inventory of every skill and agent with its origin, state and use, and what was not used in 90 days |
| Projects | transcripts | each project's last work, sessions, active days, work and agents' share, and a selected project's days and findings |
| Sources and privacy | all sources | what each figure is read from, the measures, and what the tool keeps: nothing of its own |

Tokens are shown as four real components: fresh input, cache read, cache creation
and output. Cache reads are the same context re-read cheaply on every turn and
sum to billions, so they are shown apart and never folded into a single headline.
Session sizes use work tokens, which is fresh input plus output. The
skill-invocation counts are explicit `Skill`-tool calls only; a skill used
implicitly is not counted, and the page says so rather than guessing.

## Token accounting

Consumption is counted in tokens and never in a currency: no price table is
read or kept. The reader adds an `accounting` block to the data it serves, one
entry per period the interface offers: the last 7, 30 and 90 days, and all
recorded time. Each entry gives the four token kinds and the work tokens in
total, by project, by model, by agent (the main session is the agent `null`)
and by day, each with its share of the work; the subagents' share; and the
heaviest sessions that ended in the period.

Work tokens, fresh input plus output, are the measure every share and ranking
uses. Cache writes and reads are reported beside them, never added in, so a
long session is not ranked first merely for rereading its own cache. Every
group sums to the period's totals by construction. A record with no date
cannot be placed in a period: it counts in all time only, and the number of
such messages is reported.

The terminal report, `python3 control-center/reader.py --report`, prints the
last 30 days of it.

## Inventory and tier conformance

The reader lists every installed skill and agent with its path, its
description, its use and last use, and where it comes from: a copy of the
repository, a link to the repository, or a link to somewhere else, named. Each
is compared with the repository byte for byte, `current` or `differs`, and
what the repository has that this machine lacks is listed. A skill linked from
another tool's copy of this suite shows as such, with its own content.

Tier conformance reads `model-routing`'s `agent-tiers.md`. An agent whose rule
is a floor, `independent-verifier-floor` or `security-driving-signal` on every
dispatch, must run on the strongest tier, resolved by the configuration's
`model_routing.strongest` or the documented default mapping; each dispatch is
judged on the model most of its messages used. A rule that depends on the
slice, `table`, `lead` or conditional, is shown and never judged, because
transcripts do not carry the slice's classification.

## The Token Optimization Advisor

The Optimization tab analyses your real session evidence and surfaces concrete,
evidence-based opportunities to reduce unnecessary token consumption. It never
invents a finding: every finding is backed by counts that actually appear in the
transcripts, and a session with no qualifying signal produces none.

It detects repeated exploration of the same files, high edit churn, repeated
command shapes, low context reuse, several large outputs, an over-broad single
session, and a project re-explored across sessions. Each finding states what was
observed, a recommendation, a concrete example and the potential benefit, with a
severity. Most findings are medium or lower by design.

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

## Reports and export

Two exports, generated in the browser from the loaded data, with no
server-side file writing: **Export report** writes a Markdown report of the
chosen period (consumption by kind, the findings ranked by tokens at stake
with their action, tier conformance, the installation against the
repository), and **Export data** writes the full data as JSON. Both hold
aggregate figures only, never transcript content.

## Language and theme

The interface is available in English and French, switched live with the language
button and remembered per browser. English is the fallback. The theme follows
your system by default and can be toggled to an explicit light or dark, also
remembered. Both are stored only in your browser and never sent anywhere.

## Privacy

- The server binds to loopback (`127.0.0.1`) and never to a public interface.
- It reads your transcripts and configuration and keeps no separate store of its
  own, so there is nothing of its own to leak or to clear.
- The configuration reader drops any credential-shaped field as defence in depth,
  though by contract the configuration file holds no secret.
- To remove session history, delete the transcript files under your projects
  directory yourself. The Control Center only reads them.

## Session learning

`learning.py` reads the same transcripts for another purpose: the incidents
the suite can learn from, the corrections typed, interruptions, tool errors
and misuses, whole-file rewrites and oversized outputs, each with the agent
or skill in charge. It calls no model.

```bash
python3 control-center/learning.py scan            # read what is new
python3 control-center/learning.py digest          # what is not reviewed yet
python3 control-center/learning.py rules           # each rule, before and after
python3 control-center/learning.py mark-reviewed
```

The incidents quote what was typed, so they are kept outside the repository,
in `$CRAFT_LEARNING_HOME` (default `~/.claude/craft-learning`), and the page
never reads them. The scan also writes `summary.json` there, counts only; the
Suite screen shows it, and the terminal report prints one line from it. The
review that turns a digest into edits is the `session-learning` skill.

## Files

```
control-center/
  server.py       stdlib HTTP server, loopback only, free-port detection
  reader.py       reads transcripts, installed skills/agents, configuration
  advisor.py      the Token Optimization Advisor, pure and deterministic
  learning.py     session learning: incidents from the transcripts, no model
  test_advisor.py deterministic advisor tests, no test-framework dependency
  test_reader.py  deterministic reader tests, same convention
  test_learning.py session learning tests, same convention
  app.html        the single self-contained page, inline CSS and SVG charts
  README.md       this file
```

## Requirements

Python 3.8 or later, already present on most systems. No other dependency. The
server needs no network access and makes no outbound request.
