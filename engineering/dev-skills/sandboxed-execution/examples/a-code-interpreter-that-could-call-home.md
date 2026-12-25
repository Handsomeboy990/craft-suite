# Example: a code interpreter that could call home

A data product lets an assistant write and run Python on the user's uploaded
spreadsheet. The first version runs the code in a container on the application
servers, with the application's environment and outbound network.

The escape suite, run against it, finds:

- `os.environ` returns the database URL and the model provider's key;
- the code reaches the cloud metadata address and an internal admin service;
- a loop allocating memory takes down the worker serving other users;
- a file written in one run is readable in the next user's run.

The isolation decision, written with threat-modeling: many tenants, code
steered by whatever text the model read, so a boundary that does not share the
host kernel, one micro virtual machine per run, destroyed afterwards.

The profile: no network at all, the spreadsheet passed in as a file, no
environment from the host, a non-root user, two minutes of wall time, one
gigabyte of memory, 64 processes, 200 megabytes of scratch disk, ten megabytes
of output. Charts produced are served from a separate origin; text output is
escaped before display and passed back to the model as untrusted content.

The suite is replayed: every attempt contained, each containment observed in
the run log. It runs again on every image change and every night.
