# Example: the answer was for version two

A support assistant tells customers on version 3 to open a settings page that
was removed in version 3. The article it retrieved, "Settings and exports",
covers five questions, applies to versions 1 and 2, has no owner, and was last
edited two years ago. A newer article for version 3 exists but is titled
"What's new in 3.0".

Changes:

- "Settings and exports" splits into five articles, one question each, titled
  in the customers' words: "How do I export my invoices?" and so on.
- Every article gets `version`, `audience`, `visibility`, `owner` and
  `reviewed` as metadata. Retrieval filters by the customer's version before
  ranking.
- The version 3 content moves into the matching how-to articles; the release
  note stays a release note.
- Articles past their review date are excluded from the assistant's retrieval
  until their owner checks them.

The evaluation set: forty real questions from last month's tickets, each with
the article that should answer it. Baseline before: the right article in the
top three for a share of questions, recorded with the date. After the split
and the filter, the same set is run again and both figures are reported as
measured.
