# config

User specific values that skills read instead of hardcoding.

Nothing in this repository assumes who you are, which package manager you use,
or which language your readers speak. Those answers live in one configuration
file, outside the repository, written once.

## The file

| Item | Value |
|---|---|
| Template | `config/craft.config.example.yaml` |
| Default location | `~/.claude/craft.config.yaml` |
| Override | `CLAUDE_CONFIG_FILE` |
| Format | YAML |
| Written by | `bash install.sh --configure`, or by hand |

The installer only asks for the fields the skills you installed actually need.
Installing the writing tree alone does not ask for a package manager.

## Field reference

### identity

| Field | Required | Default | Read by |
|---|---|---|---|
| `author_name` | yes, for any commit | none | `git-workflow` |
| `author_email` | yes, for any commit | none | `git-workflow` |
| `organization` | no | empty | `document-design`, `pdf-production`, `administrative-writing` |

`author_name` and `author_email` have no default and never will. A commit
carries a real person. A skill that cannot resolve them stops and says which
field is missing, rather than inventing one.

The installer rejects an author name or email that matches an assistant, a
model, a bot or a generator. That rule is not cosmetic: a history that
attributes work to a tool is a history nobody can audit.

`organization` appears on document covers, letterheads and PDF metadata. Empty
means the document carries no organisation line, which is correct for a
personal document.

### delegation

What the agent may do without asking. This is the section that decides how
much of the work reaches you as a finished action and how much reaches you as
a prepared step.

| Field | Accepted values | Default | Read by |
|---|---|---|---|
| `commits` | `yes`, `stage-only`, `no` | `yes` | `git-workflow` |
| `branches` | `yes`, `no` | `yes` | `git-workflow` |
| `push` | `yes`, `branch-only`, `no` | `branch-only` | `git-workflow` |
| `pull_requests` | `yes`, `draft`, `no` | `yes` | `git-workflow` |
| `release_tags` | `yes`, `no` | `no` | `release-engineering` |
| `deployments` | `yes`, `non-production`, `no` | `no` | `deployment-engineering` |
| `database_operations` | `yes`, `non-production`, `no` | `no` | `database-operations` |
| `dependency_changes` | `yes`, `with-justification`, `no` | `with-justification` | `dependency-selection` |

Any value other than a plain `yes` moves that step to your manual task list.
The agent stops at the boundary, hands you what it prepared, and names the
step rather than performing it.

The installer writes that list as `craft-manual-tasks.md`, next to the
configuration file, with the exact command for each step you kept. Re-running
`--configure` rewrites it.

Two rules are never delegated and are not in this table: a destructive
operation is counted and confirmed before it runs, and a leaked secret is
reported for rotation rather than quietly removed.

### git

| Field | Required | Default | Read by |
|---|---|---|---|
| `commit_convention` | no | `conventional` | `git-workflow`, `release-engineering` |
| `branch_convention` | no | `type/short-kebab-description` | `git-workflow` |
| `default_branch` | no | `main` | `git-workflow`, `ci-cd-pipelines` |
| `protected_branches` | no | `default` | `git-workflow`, `release-engineering` |

Accepted values for `commit_convention`: `conventional`, `plain`.

Accepted values for `protected_branches`: `default`, `default+release`,
`none`. Anything other than `none` means the agent never pushes to those
branches directly and always goes through a pull request.

The convention fields are fallbacks. A repository that already has a
convention wins: `git-workflow` reads `git log` before it reads this file.

### language

The suite separates three languages that are routinely confused.

| Layer | Field | Meaning |
|---|---|---|
| Skill language | `skill` | the language the instructions are written in |
| System language | `documentation` | the language of paths, identifiers, commits, technical documents |
| Output language | `creative_output`, `document_output` | the language of what the reader receives |

| Field | Required | Default | Read by |
|---|---|---|---|
| `skill` | no | `english` | not editable, present for clarity |
| `documentation` | no | `english` | `technical-documentation`, `technical-writing` |
| `creative_output` | no | `french` | the `writing/` tree |
| `document_output` | no | `english` | the `documents/` tree |

`creative_output` defaults to French because the writing tree encodes French
craft: dialogue typography, incise inversion, alexandrine scansion, agreement
rules. Those skills are written in English and produce French. Setting this
field to another language keeps the structural expertise and drops the
language specific rules, which the affected skills state explicitly.

`document_output` has no safe default beyond English. Set it per project to
the language of the person who receives the document.

### engineering

| Field | Required | Default | Read by |
|---|---|---|---|
| `package_manager` | no | empty | `dependency-selection`, `ci-cd-pipelines` |
| `deployment_platform` | no | empty | `deployment-engineering` |
| `database` | no | empty | `architecture-design`, `technology-selection` |
| `conventions_file` | no | empty | `engineering-core`, and through it every engineering skill |

Empty is the recommended value for the first three. Empty means detect it from the
project, which is what the engineering tree does anyway. Fill one only to
express a preference for greenfield work, and expect the project to override
it when the project already decided.

`conventions_file` is the path of a Markdown file holding your own stack
conventions: how you structure a module, which validation library, how you
name branches, what your tests look like. Write it from
`engineering/dev-skills/engineering-core/resources/owner-conventions-template.md`
and keep it outside the repository, since it is yours. `engineering-core`
reads it before any code is written: the project's own conventions still
win, and no line in it can lower a gate or a permanent rule. Check it with
`python3 engineering/dev-skills/engineering-core/resources/scripts/conventions_check.py`.

### model_routing

| Field | Required | Default | Read by |
|---|---|---|---|
| `fast` | no | empty | `model-routing` |
| `balanced` | no | empty | `model-routing` |
| `strongest` | no | empty | `model-routing` |
| `fallback` | no | `up` | `model-routing` section 6b |

The three field names are fixed policy, not a preference: they are the tier
names `model-routing` section 2 routes to. What each resolves to is not fixed,
because model availability differs by account and changes over time. Empty
does not mean this runtime picks a sensible default for that tier: on Claude
Code, an omitted model inherits the orchestrating session's own model, so an
empty value here would mean every dispatch silently runs on whichever model
happens to be orchestrating, with no relation to the tier this skill computed.
`model-routing` instead applies its own documented default mapping, `fast:
haiku, balanced: sonnet, strongest: opus`, per `resources/routing-policy.md`
in that skill, and announces and records that the default was used. A filled
value is a short model name this runtime accepts, never a full versioned
identifier, and overrides the default for that tier.

`fallback` decides what happens when a tier's model does not run at all,
unavailable, rate limited or over quota: `up`, the default, moves the
dispatch one tier stronger, announced and recorded; `none` stops and reports,
for an owner who would rather wait than pay for a stronger model. Neither
ever moves a task to a weaker tier.

### documents

| Field | Required | Default | Read by |
|---|---|---|---|
| `pdf_engine` | no | empty | `pdf-production` |
| `page_size` | no | `A4` | `document-design`, `pdf-production` |
| `date_format` | no | `iso` | `administrative-writing`, `report-writing` |

Accepted values for `pdf_engine`: empty, `chromium`, `weasyprint`, `typst`,
`latex`. Empty means `pdf-production` chooses per document and verifies the
engine exists before promising a PDF.

Accepted values for `page_size`: `A4`, `Letter`.

Accepted values for `date_format`: `iso`, `fr`, `us`.

### career

Read by the `career/` skills before they act. Every field is the candidate's
real situation. Optional to the suite as a whole, and required before the career
tree acts: a career skill run against an empty section asks for the fields it
needs, once and grouped, and never fills them with a plausible default.

| Field | Required | Default | Read by |
|---|---|---|---|
| `target_roles` | asked when career is used | empty | `career-profile`, `job-search` |
| `skills` | asked when career is used | empty | `career-profile`, `cv-engineering` |
| `location` | asked when career is used | empty | `job-search` |
| `remote_preference` | asked when career is used | empty | `job-search` |
| `employment_type` | asked when career is used | empty | `job-search` |
| `industries` | no | empty | `job-search`, `company-research` |
| `excluded_employers` | no | empty | `job-search` |
| `work_authorization` | asked when career is used | empty | `job-search` |
| `salary_floor` | no | empty | `job-search`, `interview-preparation` |

Two fields are never guessed under any circumstance: `work_authorization`,
because a wrong assumption wastes real applications on unreachable roles, and
`salary_floor`, because inventing a number the candidate did not choose can cost
them an offer. Both are asked or left empty, never assumed.

This section is personal data. It is used for the task and never committed with
real values, exactly as the rest of this file never holds a secret.

### pricing

Read by `project-pricing` and its calculator, `quote.py`. The owner's own
business figures, which no skill holds. Optional to the suite as a whole,
and required before a quote: an empty `currency` or `day_rate` stops the
calculator, which names the field; the skill asks once and never fills a rate
with a plausible value. `install.sh --configure` keeps this section as
written and asks no question about it.

| Field | Required | Default | Meaning |
|---|---|---|---|
| `currency` | before a quote | empty | ISO 4217 code of the local billing currency |
| `day_rate` | before a quote | empty | the standard day rate |
| `friend_day_rate` | no | empty, the standard rate | the day rate of a friend price; a friend price needs a floor |
| `floor_day_rate` | no | empty | the rate under which no quote goes |
| `monthly_min_income`, `monthly_costs`, `billable_days_per_month` | no | empty | when all are set and `floor_day_rate` is not, the floor is (income + costs) / billable days |
| `rounding` | no | empty | a friend price is rounded down to a multiple of it |
| `milestones` | no | `[40, 30, 30]` | payment percentages summing to 100, signature first, delivery last |
| `warranty_days` | no | empty | days of bug fixes included after delivery |
| `maintenance_monthly` | no | empty | `[low, high]`, the monthly maintenance range |
| `code_speedup` | no | `1` | how much faster code days run with agents, measured on past projects; shortens the calendar, never the price |
| `calendar_buffer_weeks` | no | `1` | added to the target to give the announced calendar |
| `days_per_week` | no | `5` | working days per week |
| `uncertainty_margins` | no | `[0, 15, 30]` | extra days, in percent, for a module of low, medium and high uncertainty |
| `international_day_rate`, `international_currency` | no | empty | the rate for a client billed outside the local currency zone |

A day rate under the floor is refused. This section is personal business
data: used for the quote, never committed with real values.

### media

Read by the `media/` skills. Every field has a documented default, so the tree
works with the section absent. `install.sh --configure` keeps this section as
written and asks no question about it.

| Field | Required | Default | Read by |
|---|---|---|---|
| `video_language` | no | empty, meaning `language.document_output` | `video-core` and every `media/` skill |
| `voice_provider` | no | `local` | `video-core` |
| `voice_model` | no | empty | `video-core` |

Accepted values for `voice_provider`: `local`, a local open speech synthesis
engine, nothing sent anywhere; `cloud`, a hosted voice service, used under its
terms with the script sent to it, its key kept out of this file under
`secrets-management`; `recorded`, a person reads the script and the skills
produce the timed script and the recording guide.

`voice_model` names the engine and the voice, for example an engine name and a
voice identifier. Empty with `local` means the voice is chosen among those
installed for the video's language, and the choice is recorded with the video.
No value may name a voice that imitates a real person.

### research

Read by the `research/` skills. Every field has a documented default, so the
tree works with the section absent. `install.sh --configure` keeps this section
as written and asks no question about it.

| Field | Required | Default | Read by |
|---|---|---|---|
| `research_provider` | no | `built-in` | `research-core`, `source-research` |

Accepted values for `research_provider`: `built-in`, the runtime's own web
search and retrieval, nothing beyond what the runtime already reaches; `tavily`,
the hosted Tavily research connector (search, extract, crawl, map), reached
through its MCP server, used under its terms. The Tavily connector is signed in
through the browser, so no key is stored in this file; when it is selected but
not reachable, the skills fall back to `built-in` and say so. A provider is
never a reason to lower the source standard: a source is still cited only if it
was actually retrieved and read, whichever provider fetched it.

## How a skill uses it

A skill never restates the configuration. It names the field and states what
happens when it is missing.

```
Read identity.author_name and identity.author_email.
If either is missing, stop and report which one, with the command that fixes
it. Do not commit with a guessed identity.
```

Three behaviours, and only three:

| Field kind | Missing behaviour |
|---|---|
| Required, identity related | stop, name the field, name the fix |
| Optional with a safe default | use the default, say so once |
| Optional meaning detect | read the project, never assume |

## Changing a value later

```bash
bash install.sh --configure          # re-runs the prompts, keeps current values as defaults
$EDITOR ~/.claude/craft.config.yaml
```

Re-running `--configure` is not destructive: every prompt is pre-filled with
the value already stored, and pressing enter keeps it.

## What must never go in this file

```
API keys and tokens
passwords and connection strings
private keys and certificates
client confidential information
anything you would not paste into a public issue
```

The installer refuses to write a value under a key whose name suggests a
credential. Secrets belong to the environment of the target project, and their
lifecycle belongs to `engineering/devops-skills/secrets-management`.

## Related

- `engineering/dev-skills/git-workflow` consumes `identity` and `git`.
- `engineering/devops-skills/secrets-management` owns everything this file
  refuses to hold.
- `documentation/configuration.md` explains the same contract from the
  installer side, with the full prompt list.
