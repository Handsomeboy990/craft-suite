# sandboxed-execution

Runs code supplied at run time, by a model, an agent or a user, inside an
isolation chosen for the threat: no network, secrets or host mounts by default,
a non-root identity, limits on every resource, a fresh sandbox per run and
tenant, output treated as untrusted, every run logged, and an escape suite
replayed on every change.

- Inputs: the feature that executes code, its threat model, the runtime.
- Outputs: isolation decision, sandbox profile, escape test results, execution
  log design.
- Depends on: engineering-core.
- Lateral: threat-modeling, security-architecture, containerization,
  secrets-management, rate-limiting, llm-integration.

The question is what the code can reach when it does the worst thing it can.
