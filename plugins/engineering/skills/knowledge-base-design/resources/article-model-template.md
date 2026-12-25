# Article model

## Types

| Type | Answers | Required sections |
|---|---|---|
| how-to | one task | goal, prerequisites, steps, result |
| troubleshooting | one symptom | symptom, likely causes in order, fix per cause |
| reference | one thing | description, values, limits, related |
| policy | one rule | rule, who it applies to, exceptions, contact |
| concept | one idea | explanation, why it matters, next articles |

## Metadata schema

| Field | Values (closed list) | Required |
|---|---|---|
| type | how-to, troubleshooting, reference, policy, concept | yes |
| product / area | | yes |
| version | list, or all | yes |
| audience | customer, administrator, agent, internal | yes |
| locale | | yes |
| visibility | public, signed-in, internal | yes |
| owner | team or person | yes |
| reviewed | date | yes |

## Lifecycle

| Type | Review interval | Stale rule | Retirement |
|---|---|---|---|
| | | excluded from model retrieval past review date | redirect or gone |

## Retrieval evaluation set

| Question (real, from a ticket or search) | Article that should answer | Retrieved in top 3? run date |
|---|---|---|
| | | |
