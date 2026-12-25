# Craft Suite

Expertise systems for an agent, in one repository: **write**, **produce
documents**, **build software**, **secure it**, **research**, **run a job
search**, **find and evaluate opportunities**, and **review your own work**.

Called `claude-writer-suite` until 3.0.0, when the writing tree stopped being
the whole of it.

205 skills and 45 agents. Not prompts: numbered protocols, decision criteria,
scoring grids and review procedures, each with a stated threshold for what
counts as finished.

[Version francaise](overview.fr.md)

```
craft-suite/
├── shared/           2 cross domain skills, called by every tree
├── writing/         42 creative writing skills
├── documents/        9 professional document skills
├── engineering/     100 software skills
├── agents/          46 role definitions, repository wide
├── security/        15 defensive security skills
├── research/         6 general research skills
├── career/           7 job search and application skills
├── opportunity/      9 ideation, hackathon and business skills
├── media/            7 project demo and presentation video skills
├── growth/           8 search, answer-engine and agent visibility skills
├── config/           user specific values, nothing hardcoded
├── control-center/   optional local dashboard, zero dependency
├── plugins/          per-domain plugin bundles, generated from the trees
├── documentation/    technical documentation of the trees
└── tests/            six validation scripts
```

## Why it exists

An agent that writes a chapter, a letter or an endpoint will produce something
plausible on the first attempt. Plausible is not the same as correct, and the
gap only appears later: at the deadline, in the reader's hands, in production.

Every skill here encodes the same shape. What the work is for. How it is done,
as a numbered procedure. What must be verified before it is called finished.
What score it has to reach. What it refuses to do.

## Language

The repository separates three languages that are routinely confused.

| Layer | What it is | Value |
|---|---|---|
| Skill language | the instructions themselves | English, every skill |
| System language | paths, identifiers, config keys, commits | English |
| Output language | what the reader receives | theirs, set per project |

Skills are written in English so the system is usable internationally. What
they produce is a separate decision: `language.creative_output` defaults to
French because the writing tree encodes French craft, and
`language.document_output` is set to the language of whoever receives the
document. The French reference material in `writing/resources/` stays French,
because it is what the skills produce rather than how they are instructed.

## The trees

### shared

Two skills that belong to no domain and are called by all of them.

| Skill | Runs | Produces |
|---|---|---|
| [project-brief](../shared/project-brief/) | before the work | the agreement the work is measured against |
| [self-critique](../shared/self-critique/) | after the work | the corrected result, and what was found |

`project-brief` inspects what exists, asks the decision-critical questions once
in a single batch, and records an assumption for everything it did not ask.
`self-critique` selects the professional roles that will actually receive the
work, runs one pass per role, and fixes what it finds rather than reporting it.

### writing

Creative writing. The agent works as novelist, screenwriter, editor, critic,
researcher, proofreader and beta reader, from a short story to a saga.

| Category | Skills | Purpose |
|---|---|---|
| [core](../writing/core/) | 14 | foundations and production |
| [genres](../writing/genres/) | 15 | thriller, mystery, fantasy, SF, romance, historical |
| [poetry](../writing/poetry/) | 5 | French prosody and four forms |
| [quality](../writing/quality/) | 8 | diagnosis, rewriting, correction, validation |

Index: [writing/README.md](../writing/README.md).

### documents

Professional documents that are delivered to someone.

| Category | Skills | Question it answers |
|---|---|---|
| [documentation](../documents/documentation/) | 4 | how the reader understands and uses the system |
| [administrative](../documents/administrative/) | 1 | how a formal document survives being filed and quoted |
| [publishing](../documents/publishing/) | 2 | how it looks, paginates and renders |
| [communication](../documents/communication/) | 2 | what a brand says, in which words, approved by whom, and on which channels |

Four rules run through the tree: the audience is named before the first
sentence; the output language is the recipient's; nothing is asserted that was
not verified; and a generated PDF is not a finished PDF until the rendered
pages have been looked at.

Index: [documents/README.md](../documents/README.md).

### engineering

Software engineering and project delivery. The agent takes a specification and
delivers a system that is implemented, tested, documented, deployed and
verified in production.

| Category | Skills | Question it answers |
|---|---|---|
| [dev-skills](../engineering/dev-skills/) | 71 | how a change is made correctly |
| [delivery-skills](../engineering/delivery-skills/) | 12 | what to build, in what order, with what approval |
| [devops-skills](../engineering/devops-skills/) | 17 | how the system runs, deploys and restores |

Stack and platform agnostic: the system reads the project it is given rather
than assuming its shape. The forty-five agents are not a category of this tree:
they are a repository-wide layer, at [agents](../agents/), who owns what and
what is handed on.

Index: [engineering/README.md](../engineering/README.md).

### security

Defensive security and, under written authorization only, assurance. The agent
builds a system harder to attack and audits one that exists, ranking every
finding by reachability and fixing what code can fix.

| Category | Skills | Question it answers |
|---|---|---|
| [secure-development](../security/secure-development/) | 9 | how a system is built and hardened to resist attack |
| [security-assurance](../security/security-assurance/) | 6 | what is wrong in a system that exists, without breaking it |

Two rules never bend: no offensive action without written, specific, in-scope
authorization on record, and no audit ever concludes that a system is secure. It
reports which checks were run, with which results, on which revision. The
engineering tree's `security-audit` and `security-testing` stay where twelve
execution plans call them; this tree governs their posture.
`vulnerability-assessment` declares `security-audit`, so `--security` resolves
that dependency and installs it, with the three skills it declares in turn.
`security-testing` is not declared by any security skill and stays in the
engineering tree alone.

Index: [security/README.md](../security/README.md).

### research

General-purpose research for a decision, distinct from the writing tree's
`research-director`, which serves fiction. The agent states the question, finds
and reads the sources, verifies what carries weight, and writes an answer a reader
can act on and check.

| Category | Skills | Purpose |
|---|---|---|
| [research](../research/) | 5 | framing, gathering, verification, comparison, synthesis |

A source is cited only if it was actually consulted, and a gap is stated honestly
rather than filled with a plausible invention.

Index: [research/README.md](../research/README.md).

### career

Helping a real person find and win real roles. The agent builds an honest
profile, finds real openings from live sources, renders a CV and cover letter
that survive both a parser and an interview, researches the employer, and
rehearses the conversation.

| Category | Skills | Purpose |
|---|---|---|
| [career](../career/) | 7 | profile, job search, CV, cover letter, company research, interview prep |

Nothing about the outside world is invented: a listing is traced to a live source
or withheld. Nothing about the candidate is claimed that they cannot support.

Index: [career/README.md](../career/README.md).

### opportunity

Discovering and evaluating opportunities, whatever their shape: ideas, hackathons,
clients, markets. One method runs through all of it: discover a field, evaluate it
against reality, recommend a few with reasoning, never dump a hundred.

| Category | Skills | Question it answers |
|---|---|---|
| [ideation](../opportunity/ideation/) | 3 | which ideas are worth pursuing, and how to test them |
| [hackathons](../opportunity/hackathons/) | 3 | which hackathon to enter and how to win it |
| [business](../opportunity/business/) | 3 | who to sell to, how to reach them, whether the market is real |

Every opportunity is grounded in something verifiable or marked a hypothesis,
never fabricated. The deliverable is the evaluated few with their next steps.

Index: [opportunity/README.md](../opportunity/README.md).

### media

Videos that present a project, often one other people built: product demos,
project presentations, short vertical cuts and tutorials, with a voice-over and
animation. The owner's written permission comes first, what is shown runs or is
labelled as staged, every video has captions and a measured mix, one command
re-renders it from its sources, and it is handed over, never published by an
agent. Constitution: `media/video-core`.

Index: [media/README.md](../media/README.md).

## Installation

No dependencies: the repository is Markdown and shell. Clone it and run
`bash install.sh`. Nothing is installed until you choose: with no argument the
installer asks what you actually do and installs only that, whether a whole
tree, one category of a tree, or a single skill with its dependencies
resolved. A developer is never given a novelist's toolkit, and a novelist is
never given the engineering tree. `bash install.sh --configure` then writes
your configuration.

Every scope, flag and category, the target directories, and installing
without cloning: [installation.md](installation.md).

## Configuration

Nothing assumes who you are, which tools you use, or which language your
readers speak. `bash install.sh --configure` asks only the fields relevant to
what you installed, each with a recommended answer already selected. Two
fields have no default, ever: `identity.author_name` and
`identity.author_email`, because a commit carries a real person.

The `delegation` section decides what the agent may do on its own: commits,
branches, push, pull requests, release tags, deployments, database operations
and dependency changes. Anything you keep is prepared and handed over with its
command, never performed anyway, and never silently skipped.

The prompts, the delegation fields and their values:
[configuration.md](configuration.md). Field reference:
[config/README.md](../config/README.md).

## Which skill do I need

| Situation | Skill |
|---|---|
| I am starting a project of any kind | `shared/project-brief` |
| I finished something and want it checked | `shared/self-critique` |
| I am starting a novel | `writing/core/novel-architect` |
| My scene is flat | `writing/core/scene-builder` |
| Every character speaks alike | `writing/core/dialogue-master` |
| My middle sags | `writing/quality/story-doctor` |
| Is this publishable | `writing/quality/literary-critic` |
| A partner must integrate with our API | `documents/documentation/technical-writing` |
| A customer cannot find how to do something | `documents/documentation/user-documentation` |
| Leadership must decide | `documents/documentation/report-writing` |
| A formal letter has to be sent | `documents/administrative/administrative-writing` |
| The client wants a PDF | `documents/publishing/pdf-production` |
| A brand needs an editorial line or a tone of voice | `documents/communication/editorial-line` |
| A brand needs a content calendar, social posts or a moderation policy | `documents/communication/social-content` |
| I have a coding task | `engineering/dev-skills/engineering-orchestrator` |
| I have a bug | `engineering/dev-skills/debugging` |
| I have a specification, not a task | `engineering/delivery-skills/delivery-orchestrator` |
| Something must be deployed | `engineering/devops-skills/devops-core` |
| I need to threat-model or audit a system | `security/secure-development/security-core` |
| I have written authorization to test a system | `security/security-assurance/authorized-pentesting` |
| I need to research a question with real sources | `research/research-core` |
| I am job hunting | `career/career-core` |
| I need ideas, and then the good ones | `opportunity/ideation/opportunity-core` |
| I want to find and win a hackathon | `opportunity/hackathons/hackathon-discovery` |
| I need to find clients or size a market | `opportunity/business/client-discovery` |
| I need a demo or presentation video of a project | `media/video-core` |

Full directory: [documentation/skills-guide.md](skills-guide.md).

## Using a skill

Every skill is a self-contained directory:

```
skill-name/
├── SKILL.md      the expertise: procedure, thresholds, refusals
├── README.md     summary, inputs, outputs, dependencies, configuration
├── examples/     at least one worked example
└── resources/    at least one grid, checklist or reference
```

The README states its dependencies in four lines. `Depends on: nothing` means
it works alone; copy the directory and use it. A skill that depends on another
refers to it rather than restating it, so the other one is needed too.

Ten skills depend on nothing and work entirely on their own, one per tree plus
the operations and shared constitutions:
`shared/self-critique`, `shared/project-brief`,
`writing/core/writing-constitution`,
`documents/documentation/document-core`,
`engineering/dev-skills/engineering-core`,
`engineering/devops-skills/devops-core`,
`security/secure-development/security-core`,
`research/research-core`,
`career/career-core`,
`opportunity/ideation/opportunity-core`,
`media/video-core`.

## Agents

Thirty-seven role definitions, for a runtime that supports subagents.

```
Skill          how this kind of work is done correctly
Agent          who owns this piece of work, what they may touch, what they hand on
Orchestration  which agents run, in what order, and where the gates are
```

An agent is thin by design: it names the skills it uses and never restates
them. For a single task the skills alone are enough; install with
`--no-agents` and let `engineering-orchestrator` sequence them in one context.

Detail: [documentation/agents.md](agents.md).

## Dependencies between skills

```
project-brief
    -> requirements-analysis -> architecture-proposal -> validation-gate
    -> implementation -> testing-quality -> security-audit
    -> code-review-protocol -> release-readiness
    -> self-critique
```

Each tree has one constitution that every skill in it refers to and none
restates:

| Tree | Constitution |
|---|---|
| writing | `writing/core/writing-constitution` |
| documents | `documents/documentation/document-core` |
| engineering | `engineering/dev-skills/engineering-core` |
| engineering, operations | `engineering/devops-skills/devops-core` |
| security | `security/secure-development/security-core` |
| research | `research/research-core` |
| career | `career/career-core` |
| opportunity | `opportunity/ideation/opportunity-core` |
| media | `media/video-core` |

`tests/validate-orchestration.sh` verifies that every declared dependency and
every cross reference resolves, so the declarations are accurate rather than
aspirational.

## What the system refuses

```
guessing anything the repository can establish
asserting without having run it
writing a command into a document without running it first
inventing a legal reference, a registration number or an institution
leaving fake functionality on a reachable path
writing production code before the architecture is approved
weakening a test to obtain a green pipeline
hardcoding a value that varies by environment
running a destructive statement without counting the rows first
declaring a deployment successful without exercising a journey
delivering a PDF whose pages were never rendered and looked at
attributing a commit to a tool
```

Two prohibitions apply to every file in the repository, including this one:
**no emoji**, **no em dash**. Both are enforced by
`tests/validate-rules.sh`.

## Plugins

The suite also ships as Claude Code plugins, one per domain, so a user can add
a marketplace and install only the domains they want. The trees are the single
source of truth: the bundles under `plugins/` are generated from them by
`bash plugins/build.sh`, and `tests/validate-plugins.sh` verifies they stay in
sync. The `install.sh` path keeps working unchanged.

The plugins, what each bundle carries and the marketplace command:
[plugins.md](plugins.md).

## Control Center

An optional local dashboard, zero dependency, that reads the session data,
skills and configuration already on the machine and answers four questions on
five screens: where the tokens went, which models served the work, how the
installation compares with the repository, and what each project took. All of
it in tokens, never in a currency.

Its Suite screen also shows the counts of session learning: the incidents
`control-center/learning.py` reads from the transcripts without a model,
the corrections you typed, interruptions, tool errors, which agent or skill
was in charge, and the rules due for review. The review itself is the
`session-learning` skill, and it changes nothing before you approve.

```bash
bash install.sh --control-center     # starts a local server, opens the browser
bash install.sh --report             # the same figures as a terminal report
```

It is optional: every skill works without it. It binds to `127.0.0.1` only,
reads local files, and keeps nothing of its own. Every figure is read from the
real local data; a metric that cannot be established is shown as unavailable,
never invented. Detail: [control-center.md](control-center.md),
[control-center/README.md](../control-center/README.md).

## Validation

```bash
bash tests/validate-structure.sh      structure and metadata of every skill
bash tests/validate-rules.sh          emoji, em dash, secrets, hardcoded identity
bash tests/validate-orchestration.sh  plans, phases, agents, cross references
bash tests/validate-plugins.sh        plugin bundles in sync with the trees
bash tests/validate-model-routing.sh  routing fixtures against the tier table
bash tests/validate-counts.sh         every written count against the trees
```

All six must pass before any commit. Detail in
[tests/README.md](../tests/README.md).

## Documentation

| File | Contents |
|---|---|
| [documentation/architecture.md](architecture.md) | organisation, skill isolation, metadata |
| [documentation/skills-guide.md](skills-guide.md) | directory of every skill |
| [documentation/installation.md](installation.md) | full and per-skill installation |
| [documentation/configuration.md](configuration.md) | the configuration contract |
| [documentation/agents.md](agents.md) | skill, agent, orchestration |
| [documentation/documents-system.md](documents-system.md) | the documents tree in detail |
| [documentation/engineering-system.md](engineering-system.md) | the dev-skills layer in detail |
| [documentation/delivery-system.md](delivery-system.md) | delivery, operations and agents |
| [documentation/writing-rules.md](writing-rules.md) | the writing rules, operational form |
| [documentation/workflow.md](workflow.md) | the writing workflow, phase by phase |
| [documentation/branch-protection.md](branch-protection.md) | who may write to main and dev, and how |
| [CONTINUITY.md](../CONTINUITY.md) | state of the repository for whoever takes over |
| [CHANGELOG.md](../CHANGELOG.md) | version history |

## Contributing

Branch from `dev`. Never from `main`.

```bash
git switch dev && git pull
git switch -c feat/my-change
git config core.hooksPath .githooks    # once per clone
# work, commit
git push -u origin feat/my-change      # then open a pull request into dev
```

`main` is the release branch and receives only pull requests from `dev`,
opened by a maintainer. Both branches require a pull request, a green
`validate` run and an approval from a code owner listed in
[.github/CODEOWNERS](../.github/CODEOWNERS).

Adding a skill: create the directory with its four elements, declare the
metadata, refer to the constitution of its tree without restating it, add at
least one example and one resource, update the category index and
`documentation/skills-guide.md`, then run the six scripts.

Full rules: [CONTRIBUTING.md](../CONTRIBUTING.md). Branch rules and their setup:
[documentation/branch-protection.md](branch-protection.md).

## Philosophy

- Constraint produces style. Rules remove noise rather than freedom.
- A text is judged on its effect, never on its intention.
- A system is judged on what was executed, never on what was planned.
- Consistency is a form of respect, for the reader and for the next engineer.
- A skill must stay useful at chapter 3 and at chapter 90, at the first commit
  and at the hundredth.
- Every rule stated must be verifiable by an explicit procedure.
- Critical severity is a service, not a posture.

## Author

**Lauret Chacha**

| | |
|---|---|
| GitHub | [@Handsomeboy990](https://github.com/Handsomeboy990) |
| Portfolio | [lauret-chacha.vercel.app](https://lauret-chacha.vercel.app) |
| LinkedIn | [in/lauret-chacha](https://linkedin.com/in/lauret-chacha) |
| Email | lauretchacha@gmail.com |

## License

MIT. See [LICENSE](../LICENSE).

Copyright (c) 2026 Lauret Chacha (Handsomeboy990).
