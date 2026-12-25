---
name: support-bot-engineering
description: Builds a customer support assistant that answers only from the knowledge base and cites it, says it does not know rather than guessing, discloses that it is an assistant, hands over to a person with the conversation's context whenever asked or when a trigger fires, verifies identity before touching account data, performs account actions only as permissioned tools with explicit confirmation, never promises a refund, credit or exception the policy does not grant, keeps personal data out of logs beyond what the policy allows, and is measured by verified resolution and sampled answer quality rather than by deflection alone. Use for any chatbot, assistant or automated reply that answers a product's customers or users.
license: MIT
metadata:
  category: dev-skills
  version: 1.0.0
  depends_on: [engineering-core, llm-integration]
  outputs: [assistant-scope, escalation-rules, action-permissions, support-evaluation-set, quality-review-record]
---

# Support Bot Engineering

A support assistant speaks for the company to someone who has a problem. Every
answer it gives is a commitment the company may be held to, about a product the
customer is already struggling with. A wrong answer delivered fluently costs
more than no answer: the customer acts on it, then comes back angrier, to a
person who must undo it.

`llm-integration` owns the model mechanics: the prompt as a contract, the
evaluation discipline, grounding, budgets, guardrails. This skill owns what a
support assistant adds: scope, honesty about its limits, the handover to a
person, identity, actions on accounts, and how support quality is measured.

## 1. Scope, written before the prompt

```
answers     the questions the knowledge base covers, for this product
never       legal advice, medical or financial advice, anything about another
            customer, promises the policy does not contain, guesses
actions     the list of account actions it may perform, each a tool
            (section 5); everything else is a handover
languages   the languages the knowledge base is reviewed in; another
            language gets a handover or an explicit limitation
```

The scope is a document the support lead signs, and the evaluation set
(section 7) tests its edges.

## 2. Grounded, cited, and able to say no

- Answers come from passages retrieved from the knowledge base designed by
  `knowledge-base-design`, filtered by the customer's product, version, locale
  and visibility.
- Each answer cites the article it used, linked, so the customer and a
  reviewer can check it.
- When no passage answers, the assistant says so and offers a person; it never
  fills the gap from general knowledge about how such products usually work.
- A policy (refund, warranty, eligibility) is quoted from its article, never
  paraphrased into something more generous.

## 3. Disclosure

The customer is told, at the start, that they are talking to an automated
assistant, in their language, and can reach a person. The assistant never
claims to be human, never invents a name and a backstory to seem so, and never
hides the way to a person behind repeated deflection.

## 4. The handover to a person

```
always      the customer asks for a person, in any words
triggers    repeated failure to answer; frustration or distress; a complaint;
            a legal, safety or data-protection matter; a payment dispute; an
            account action outside section 5; a vulnerable customer
context     the conversation, what was tried, the articles cited, the
            customer's verified identity, passed to the person, so the
            customer never repeats themselves
hours       outside staffed hours, the customer is told when a person will
            answer and how, and a ticket is created; never a dead end
```

## 5. Identity and account actions

- Account data is shown only after the customer is authenticated through the
  product's own sign-in or a verification flow owned by `authentication-security`;
  a name and an email typed into the chat are not identity.
- Each action (resend an invoice, change a delivery address, cancel an order
  within the window) is a tool with its own authorization check on the server,
  scoped to the authenticated customer, rate limited.
- The assistant states what it is about to do, with the exact values, and
  waits for an explicit confirmation before any change.
- Irreversible or money-moving actions beyond the policy's automatic cases are
  handovers, never tools.
- Every action is logged with who, what, when and the confirmation.

## 6. Personal data

- What enters the model is the minimum the answer needs; secrets, full card
  numbers and identity documents are never requested in chat, and are masked
  if typed.
- Conversation logs follow the retention and access rules of `data-privacy`;
  transcripts used for evaluation are redacted first.
- The provider's data terms (retention, training use) are read and recorded
  with their date before launch.

## 7. Evaluation and quality

- An evaluation set built from real, redacted tickets: answerable questions,
  questions outside scope, requests for a person, attempts to extract other
  customers' data or the system prompt, policy edge cases. It runs before
  launch and after every change to the prompt, the model or the knowledge base.
- After launch, a fixed share of conversations is reviewed by a person every
  week: correct, cited, in scope, handed over when it should have been.
- Measures, each with its definition, source and date: resolution verified by
  the customer or by no ticket within a stated window, wrong answers found in
  review, handover rate and time to a person, customer satisfaction where
  asked. Deflection alone is not success: a customer who gives up is counted
  as deflected.

## 8. Operations

- A switch that turns the assistant off and routes everyone to people, usable
  by support staff without a deployment.
- Alerts on spikes in handovers, wrong-answer reports or tool errors.
- A wrong answer found in review is a defect: its cause is traced (missing
  article, stale article, retrieval miss, prompt), fixed, and added to the
  evaluation set.

## 9. Prohibitions

- No answer outside the knowledge base presented as fact, and no uncited answer
  on a policy.
- No pretending to be human; no hidden or endless path to a person.
- No account data before authentication; no action without its server-side
  authorization check and the customer's explicit confirmation.
- No refund, credit, exception or promise beyond the written policy.
- No secret, card number or identity document requested in chat.
- No launch without the evaluation set passing, and no success claimed from
  deflection alone.

## 10. Protocol

1. Write the scope with the support lead: answers, never, actions, languages.
2. Confirm the knowledge base is ready with `knowledge-base-design`: metadata,
   visibility filters, stale rule.
3. Build retrieval, the prompt contract and guardrails with `llm-integration`.
4. Define the handover triggers and the context passed; wire it to the
   support tool and staffed hours.
5. Implement account actions as authorized, confirmed, logged tools, with
   `authentication-security` and `authorization-design`.
6. Apply the personal-data rules with `data-privacy`.
7. Build the evaluation set from redacted tickets; pass it before launch.
8. Launch with the off switch, alerts and the weekly sampled review; record
   every measure with its date.

## 11. Interfaces

- Upstream: `engineering-core`, `llm-integration` for the model contract and
  evaluation, `knowledge-base-design` for the corpus.
- Lateral: `authentication-security` and `authorization-design` for identity
  and actions, `data-privacy` for logs and retention, `rate-limiting` for abuse,
  `internationalization` for languages, `editorial-line` for the voice,
  `llm-gateway-engineering` for provider fallback.
- Downstream: `observability` for alerts, `analytics-instrumentation` for
  measures, `incident-response` when the assistant misleads at scale,
  `project-continuity` for scope, triggers and the evaluation baseline.

## 12. Auto-critique

Score from 0 to 5: a signed scope, answers grounded and cited with an honest "I
do not know", disclosure and a person always reachable with context, identity
before data, actions authorized and confirmed, nothing promised beyond policy,
personal data minimised, an evaluation set passed before launch, and quality
measured by verified resolution and sampled review rather than deflection.
