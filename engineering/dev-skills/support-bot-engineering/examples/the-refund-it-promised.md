# Example: the refund it promised

A shop's assistant told a customer "you can return it within 60 days for a full
refund". The policy says 30 days, unopened. The customer returned an opened
item on day 45 and posted the transcript publicly.

Traced in review:

- The refund article had been retired last year; its old version was still in
  the retrieval index because the index was rebuilt from a stale export.
- The prompt allowed the model to "help the customer with returns" without
  requiring a citation, so it combined the stale passage with general
  knowledge.

Fixed:

- The index is rebuilt from the live knowledge base on every publish, with the
  stale rule of knowledge-base-design excluding articles past review.
- Policy answers must quote the article and link it; with no policy passage,
  the assistant hands over.
- "Refund outside policy" and "how long do I have to return" are added to the
  evaluation set, with the 30-day article as the expected source.
- The customer's case goes to a person with the transcript; the company decides
  the goodwill gesture, not the assistant.

Measured afterwards: wrong policy answers in the weekly sampled review, and the
evaluation set's policy questions, both reported with dates.
