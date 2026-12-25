# library-discovery

Searches deeply and legitimately for the templates, kits and libraries a
project could build on: official registries, galleries and code hosts; facts
read at the source and dated; candidates sorted by a script into shortlist,
caution, reject or unverified; the shortlist inspected in isolation; a ranked
few handed to template-selection or dependency-selection, or a build brief
when nothing fits.

- Inputs: the need, the stack, the allowed licences.
- Outputs: search plan, candidate facts, health verdicts, inspection notes,
  ranked shortlist, build brief.
- Depends on: engineering-core.
- Downstream: template-selection, dependency-selection,
  site-template-generation.
- Run by: the library-scout agent.

```
python3 resources/scripts/candidate_health.py candidates.json
python3 resources/scripts/test_candidate_health.py
```
