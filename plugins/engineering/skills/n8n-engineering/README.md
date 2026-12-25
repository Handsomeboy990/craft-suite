# n8n-engineering

Builds and runs n8n well: the licence read for the intended use, a production
deployment with Postgres, a backed-up encryption key, TLS, access control and
queue mode when needed, credentials only in n8n's store, every workflow a
reviewed file promoted between environments, an error workflow on every
production workflow, Code and community nodes reviewed, and upgrades made from
the release notes.

- Inputs: the automation design from automation-engineering, the instance or
  the hosting target, the systems to connect.
- Outputs: licence check, deployment plan, workflow files, error workflow,
  test record, upgrade record.
- Depends on: engineering-core, devops-core, automation-engineering.
- Lateral: workflow-automation for building through the n8n MCP server.
- Run by: the n8n-engineer agent.

Checklist for a production instance: `resources/n8n-production-checklist.md`.
