# support-bot-engineering

Builds a customer support assistant that answers only from the knowledge base
and cites it, says when it does not know, discloses that it is automated, hands
over to a person with context, verifies identity before account data, performs
actions only as authorized and confirmed tools, promises nothing beyond policy,
and is measured by verified resolution and sampled review.

- Inputs: the knowledge base, redacted tickets, the support policy, the
  product's sign-in.
- Outputs: assistant scope, escalation rules, action permissions, support
  evaluation set, quality review record.
- Depends on: engineering-core, llm-integration.
- Lateral: knowledge-base-design, authentication-security,
  authorization-design, data-privacy, rate-limiting.

Deflection alone is never success: a customer who gives up is counted as
deflected.
