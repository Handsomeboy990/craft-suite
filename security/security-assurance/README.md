# security-assurance

Finding what is wrong in a system that exists. Six skills: a non-intrusive
sweep, a passive-first map of the surface, the analysis of an artifact without
its source, a site audit from its URL, and two that act on the target and are
gated hardest: running the tools and proving impact.

| Skill | Purpose | Gate |
|---|---|---|
| [vulnerability-assessment](vulnerability-assessment/) | a structured, non-destructive sweep of an owned system, ranked findings, remediation plan | ownership or a written scope |
| [authorized-pentesting](authorized-pentesting/) | active exploitation to prove impact from a confirmed finding | written, specific, in-scope authorization on record |
| [website-audit](website-audit/) | a URL-driven audit across front, back, security, performance, accessibility and design | passive on any URL, active only on an owned or authorized target |
| [reconnaissance](reconnaissance/) | passive-first attack-surface map of an owned or authorized target, provenance on every item | ownership for passive, a written scope for active |
| [offensive-tooling](offensive-tooling/) | runs offensive tools in scope, safe defaults, every invocation logged, never a bypass | written, specific, in-scope authorization on record |
| [reverse-engineering](reverse-engineering/) | how an owned or authorized compiled or obfuscated artifact behaves, with evidence and limits | ownership or written authorization, and no protection defeated |

All six refer to [../secure-development/security-core](../secure-development/security-core/)
for the authorization boundary and the severity scale.

`authorized-pentesting` and `offensive-tooling` are the only skills in the
suite that cross into offensive technique. The first step of each is always the
authorization gate, and the refusal on a system without authorization is not
negotiable by rephrasing.
