---
name: digital-law-compliance
description: Checks that a website or application, its legal pages and its flows meet the digital law of every country it is deployed in or aimed at. Determines which jurisdictions apply from where the operator is established and whose users are targeted, finds each country's digital code, data protection law and authority from live official sources, records a dated jurisdiction profile with article citations, maps every obligation onto the product's surfaces (legal notice, privacy notice, cookies, commerce information, contract flow, withdrawal, advertising and prospection, prior formalities with the authority, data protection officer, register, breach notification, transfers and hosting abroad), and verifies each on the built product with evidence. Prepares the filings, never files them; never declares a product legally compliant; hands the result to counsel. Use before a site or app launches in a country, when legal pages are written, and when a product enters a new market.
license: MIT
metadata:
  category: dev-skills
  version: 1.0.0
  depends_on: [engineering-core]
  outputs: [jurisdiction-list, jurisdiction-profile, obligation-matrix, legal-page-review, formalities-dossier, compliance-gap-report]
---

# Digital Law Compliance

A legal page is a statement made under a particular country's law, and a flow
that collects data or takes an order is regulated by it. The same contact form
can be lawful in one country and an offence in another, because one requires a
prior declaration to an authority and the other does not. This skill finds the
law that actually applies, from the law itself, and holds the product to it
article by article.

It is not legal advice and does not replace counsel. What it produces is the
work counsel would otherwise have to do first: the applicable texts, read and
cited, the obligations mapped to the product, and the gaps shown with evidence.

## 1. Which countries' law applies

A product is under the law of more than one country more often than not.

```
establishment   where the operator, and any processor, is established
targeting       whose users the product is aimed at: language, currency,
                delivery area, a country domain, local payment means, a
                local phone number, advertising bought in that country
hosting         where data is stored and processed; storage abroad is often
                a regulated transfer in its own right
sector          a regulated activity (health, finance, education, gambling,
                telecoms, press) brings its own texts on top of the general law
```

Many digital codes apply to an activity aimed at their residents even when the
operator is abroad: Benin's, for instance, covers commerce "à destination des
utilisateurs béninois" (Loi 2017-20, articles 328 and 378). Each country found
gets its own profile. When the brief does not say where the product is
deployed or whom it targets, ask; never assume the developer's own country.

## 2. Finding the law: official, live, dated

```
primary     the official text: the official journal or government gazette,
            the government's legislation portal, the parliament's adopted
            text; for data protection, the authority's own publications
amendments  every amending law found and read; a code read without its
            amendments is a different law
authority   the data protection authority, the telecoms or digital
            regulator, the consumer authority: their decisions, templates,
            forms and recommendations, which say how the text is applied
secondary   law firm summaries, trackers and articles are used to locate the
            primary text and its amendments, never cited as the authority
supplied    a document the owner gives is a source; it is identified by
            title, edition and date, and checked for later amendments
recorded    for every source: title, issuer, URL or location, edition or
            date of the text, and the date it was read
```

A text that could not be read is recorded as not read, and the obligations
that depend on it are marked NOT VERIFIED; they are never filled in from
memory. An authority's site that renders by script is read with a browser, per
`playwright-automation`, not declared unreadable after one plain fetch.

## 3. The jurisdiction profile

One profile per country, written from the sources and kept in the project's
compliance folder, from `resources/jurisdiction-profile-template.md`: scope
rules, the authority and its procedures, and each obligation with its article,
its wording summarised, its penalty where stated, and the source it was read
from. A profile is dated. It is re-checked before each launch in that country
and at least yearly, and immediately when an amendment is announced.

`resources/jurisdictions/` holds profiles already built, starting with
`benin.md`. A stored profile is a starting point, re-verified against the live
sources and dated again before it is used for a new product.

## 4. Obligations mapped to the product

Each obligation of the profile becomes one row of the obligation matrix,
`resources/obligation-matrix-template.md`, mapped to where the product meets it:

| Surface | What the law typically governs |
|---|---|
| Legal notice | who edits the service and who hosts it: names, addresses, registration numbers, publication director |
| Privacy notice | what the person must be told at collection: identity, purposes, categories, recipients, rights, retention, transfers, the data protection officer, proof of prior formalities where the law asks for it |
| Consent and cookies | when consent is required, how it is given and withdrawn, how it is proven, the authority's template for cookie information |
| Commerce information | operator identity reachable from the home page, product characteristics, prices with taxes and delivery costs, currency |
| Contract flow | steps shown, errors correctable before confirming, acknowledgement with an invoice, conditions on a durable medium, retention of the contract |
| Withdrawal and guarantees | the withdrawal period and its exceptions, conformity and hidden defects, refunds |
| Advertising and prospection | advertising identified as such; consent before electronic prospection; an opt-out in every message |
| Prior formalities | declaration or authorization with the authority before processing starts; which processing needs authorization |
| Accountability | data protection officer when required, the register of processing, impact assessment for high risk, retention limits |
| Security and breaches | security measures, notification of a breach to the authority and the people affected, and its time limit |
| Transfers and hosting | storage or processing outside the country, and the condition the law sets for it |
| Minors and sensitive data | age limits, parental consent, the categories that need authorization |

The matrix never contains an obligation without its article and source, and a
row the profile does not support is deleted, not softened.

## 5. Verifying the product

Each row gets one status, on evidence from the built product, never from the
source code alone:

```
PASS            the obligation is met; the evidence is named: the page and
                its text, the network trace with consent withheld, the
                acknowledgement email, the register entry
FAIL            not met; the gap, the article, and the owner of the fix
NOT APPLICABLE  the product does not do what the article governs, with why
NOT VERIFIED    the source was not read, or the behaviour could not be
                observed; never counted as a pass
```

Legal pages are generated from the operator's real facts, per
`site-template-generation` section 11; this skill checks that each mandatory
mention the profile lists is present, true and reachable as the law requires
(from the home page, on a durable medium, before the order).

## 6. Formalities are prepared, never filed

Declarations, authorization requests, data protection officer designations
and transfer requests are the operator's acts. This skill prepares the
dossier: the authority's current forms, the fields filled from the processing
register, the attachments the authority lists, and the time limits the law
sets. The owner files it. An agent never submits a filing, signs for the
operator, or presents a filing as made when it was only prepared. A processing
the law makes conditional on a formality is marked FAIL until the owner
provides the receipt or the authority's answer.

## 7. What the report may and may not say

The report says which obligations were checked, against which texts read on
which date, and what was found. It never says the product is legally
compliant, lawful, or safe from sanctions: the strongest statement it may make
is "no gap found against the listed articles, as read on <date>". It names
what it did not cover, every NOT VERIFIED row, and recommends review by counsel
admitted in that country before launch. Penalties are quoted from the text
only to rank the gaps, never to frighten.

## 8. Prohibitions

- No obligation, article number, time limit, fine or authority procedure
  stated from memory; every one is read at its source and dated.
- No secondary summary cited as the law.
- No jurisdiction assumed: the countries come from the brief and the evidence
  of section 1.
- No legal mention invented to fill a template; a missing fact is a question
  to the owner.
- No filing submitted, signed or reported as made by an agent.
- No "compliant" verdict; no NOT VERIFIED counted as a pass.
- No stored profile used without re-verifying it against the live sources.

## 9. Protocol

1. List the jurisdictions per section 1, with the evidence for each.
2. For each, find and read the texts and the authority's material per
   section 2; record every source with its date.
3. Write or refresh the jurisdiction profile per section 3.
4. Build the obligation matrix per section 4.
5. Verify every row on the built product per section 5.
6. Prepare the formalities dossier per section 6; hand it to the owner.
7. Write the gap report per section 7, route each FAIL to its owner, and
   recommend counsel review.
8. Re-run the matrix after the fixes, and before each launch in a new country.

## 10. Interfaces

- Upstream: `engineering-core`, `requirements-analysis` for the markets and the
  activity, `research-core` and `source-verification` for reading the texts.
- Lateral: `data-privacy` for the data inventory, minimisation, retention and
  rights as features; `site-template-generation` for the legal pages built from
  facts; `payment-engineering` for the order and refund flow;
  `email-deliverability` and `social-content` for prospection;
  `security-core` for the security measures and breach handling;
  `playwright-automation` for reading script-rendered official sites and for
  observing the product.
- Downstream: `launch-readiness`, whose legal items it supplies with evidence;
  `client-handover` for the formalities dossier; `project-continuity` for the
  profile dates and the open filings.
- Run by: the digital-law-verifier agent, named without backticks because it
  is not a skill.

## 11. Auto-critique

Score from 0 to 5: every jurisdiction justified, every text read at an
official live source with its date and amendments, a profile with an article
for every obligation, every surface of the product mapped, every row verified
on the built product with evidence, filings prepared and left to the owner, no
compliance verdict, and counsel recommended with the gaps ranked.

Threshold: no axis below 3, average at least 4. A report that states an
article, a time limit or a fine nobody read at its source scores 0 overall.
