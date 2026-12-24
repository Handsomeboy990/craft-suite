# Technical crawl checklist

Crawlability:
- [ ] robots.txt allows the important paths, blocks only what should be
- [ ] no orphaned important pages; crawl budget not wasted on infinite spaces
- [ ] legitimate search and answer-engine agents not blocked

Indexing:
- [ ] noindex only where intended; nothing that should rank is excluded
- [ ] one canonical URL per content; canonical tag agrees
- [ ] duplicates consolidated; pagination and facets declared

Status and sitemaps:
- [ ] 200 live, 404/410 gone, single 301 moved; no chains or loops
- [ ] sitemap lists canonical, indexable URLs; nothing stale

Render and speed:
- [ ] content and links in the rendered DOM; crawler can render the JS
- [ ] no cloaking; crawler sees the user's page
- [ ] Core Web Vitals measured (field then lab), mobile correct, HTTPS, no mixed content

Proof:
- [ ] before-and-after from a real tool, dated, for every fix
