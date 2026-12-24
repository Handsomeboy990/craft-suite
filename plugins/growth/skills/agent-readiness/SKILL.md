---
name: agent-readiness
description: Prepares a site for AI agents and AI crawlers as well as people: a deliberate access decision per crawler and purpose (search, answers, training) read from each vendor's current documentation and dated, content present in server-rendered HTML, semantic markup and accessible forms an agent can operate, stable URLs and machine-readable facts, optional proposals such as llms.txt labelled as unproven, and the effect measured in server logs and actual citations. Never hidden text or instructions aimed at AI systems, never a different page for an agent than for a person, never a crawler blocked or allowed by guess. Use when a site wants to be read, cited or used by AI assistants and agents, or to decide what they may take.
license: MIT
metadata:
  category: growth
  version: 1.0.0
  depends_on: [growth-core]
  outputs: [crawler-access-policy, agent-operability-audit, agent-traffic-measurement]
---

# Agent Readiness

A growing share of visits comes from software acting for a person: a crawler
gathering pages for an answer engine, an assistant fetching a page to answer a
question, an agent filling a form or comparing offers on someone's behalf. A site
is ready for them when it decides what each may take, delivers its content in a
form they can read, and lets them act through the same interface a person uses.

It is the same site for everyone. Readiness is legibility and consent, never a
separate version made to please a machine.

## 1. Access is a decision, per crawler and per purpose

Vendors run different crawlers for different purposes, and name them in their
own documentation: indexing for search, fetching for a live answer, collecting
for model training. Their names and the controls they honour change.

```
read      each vendor's current crawler documentation, with the date
decide    with the owner, per purpose: allowed, allowed on some paths, refused
write     the robots rules from that decision, one block per crawler named in
          the documentation, never a guessed name
record    the decision, the sources and their dates, beside the robots file
```

Refusing training while allowing search and live answers is a legitimate
choice, and so is the opposite. Blocking every unknown agent by reflex also
blocks the assistants that would have cited the site; allowing everything by
default gives away what the owner may have wanted to keep. The owner decides;
the agent prepares the decision and its consequences.

Robots rules are a request that well-behaved crawlers honour, not an access
control. Content that must not be taken is protected by authentication, not by
a robots line.

## 2. Content an agent can read

- The main content and its links are in the server-rendered HTML, not only
  after scripts run; many agents do not execute JavaScript.
- Headings, lists, tables and landmarks describe the structure honestly.
- Facts an agent needs (price, availability, hours, contact, dates) are in
  text and in `structured-data`, not only in images.
- Stable, readable URLs; a page that answers one question has one address.

## 3. An interface an agent can operate

Agents that act in a browser use the accessibility tree a screen reader uses.
What `accessibility-testing` requires for people is what makes a site
operable by an agent:

- every control has an accessible name, every form field a label;
- errors are announced in text, next to the field;
- no step depends only on hover, drag or a visual cue;
- no challenge that a person acting through an assistant can never pass, where
  the business wants those visitors; abuse protection is kept, and its limits
  are stated.

Where the site offers an API or a feed, it is documented and linked, so an
agent need not scrape what it could request.

## 4. Proposals, labelled as such

Conventions aimed at AI systems are proposed often and adopted slowly. A file
such as `llms.txt`, or a page summary meant for assistants, may be added when
it is cheap and true, with three conditions:

- it says nothing the pages do not say;
- it is recorded as an unproven proposal, with the date its status was checked;
- no effect is claimed for it unless measured.

## 5. Measurement

- Server logs, filtered by the user agents named in the vendors'
  documentation, verified where the vendor publishes its address ranges: which
  crawlers came, what they fetched, what they were refused.
- Referral traffic from answer engines in the analytics.
- Actual citations, checked by `generative-engine-optimization`, dated.

## 6. Prohibitions

- No hidden text, comment or instruction addressed to AI systems, and no text
  meant to steer an assistant's answer that a person cannot see.
- No different page for an agent than for a person: that is cloaking.
- No crawler name written into robots rules from memory; only from the vendor's
  current documentation, dated.
- No robots line presented as protection for content that must stay private.
- No effect claimed for a proposal such as `llms.txt` without measurement.
- No access decision taken for the owner; it is prepared and handed over.

## 7. Protocol

1. Read the server logs: which agents come now, what they fetch.
2. Read each relevant vendor's crawler documentation; record names, purposes,
   controls and dates.
3. Prepare the access decision per purpose with its consequences; the owner
   decides.
4. Write the robots rules from the decision; record it beside the file.
5. Audit readability: server-rendered content, structure, facts in text and
   structured data.
6. Audit operability with `accessibility-testing`: names, labels, errors,
   no hover-only steps.
7. Add an optional proposal file only under section 4's conditions.
8. Measure from logs, referrals and citations, before and after, dated.

## 8. Interfaces

- Upstream: `growth-core` for the honesty rules, `project-brief` for what the
  owner wants found and what kept.
- Lateral: `generative-engine-optimization` for citability and citation
  tracking, `seo-technical` for rendering and robots, `structured-data` for
  machine-readable facts, `accessibility-testing` for operability, `rate-limiting`
  and `security-headers` for abuse protection that does not block legitimate
  agents, `api-design` for an API agents can use.
- Downstream: `observability` for log analysis, `analytics-instrumentation` for
  referrals, `project-continuity` for the access decision record.

## 9. Auto-critique

Score from 0 to 5: an access decision per purpose taken by the owner and built
from dated vendor documentation, content readable without scripts, an interface
operable through the accessibility tree, proposals labelled and never claimed,
no hidden instruction or cloaking, and every effect measured from logs,
referrals or citations.
