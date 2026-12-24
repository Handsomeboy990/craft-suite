# Example: fix the defect that caps the most visibility

A crawl and the search console show three issues: a `noindex` left on the whole
blog, a slow Largest Contentful Paint, and a stale sitemap.

Ranked by what each caps: the blog `noindex` removes an entire section from the
index, so it is fixed first. The sitemap is refreshed to the canonical indexable
URLs. The LCP is a code fix, handed to performance-engineering with the SEO
decision kept here.

Proven: after a re-crawl, the blog pages are indexed (search console, dated), and
the LCP is re-measured from field data before and after. The report records each
baseline and delta with its date; nothing is claimed without the measurement.
