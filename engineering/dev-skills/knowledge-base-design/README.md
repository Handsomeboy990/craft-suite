# knowledge-base-design

Designs a knowledge base for two readers, a person searching and a model
retrieving: one question per article, metadata as data, an owner and a review
date on every article, chunking that follows structure, visibility enforced
before retrieval, gaps from real questions, success measured with an
evaluation set.

- Inputs: tickets, search logs, the product areas, the existing content.
- Outputs: article model, taxonomy and metadata, lifecycle rules, gap report,
  retrieval evaluation set.
- Depends on: engineering-core.
- Lateral: user-documentation, llm-integration, support-bot-engineering,
  internationalization, data-privacy, analytics-instrumentation.

Article count is never a measure.
