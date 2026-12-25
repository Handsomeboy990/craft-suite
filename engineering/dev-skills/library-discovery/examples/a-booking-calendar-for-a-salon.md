# Example: a booking calendar for a salon

A salon's site needs a booking calendar in its React front end: French and
English, keyboard operable, no paid licence, MIT or Apache-2.0 only.

Search questions: registry keywords "react calendar booking", "react
scheduler", "date picker accessible"; the framework's component directory;
code host topic "react-calendar" pushed in the last year.

Eleven names were found; four came only from a "best calendars" article and
were kept as names until their registries were read. The candidates file
recorded the facts read on the day:

```
shortlist   cal-a        MIT, release last month, five maintainers
caution     cal-b        Apache-2.0, a single maintainer
unverified  cal-c        no licence file in the repository; the README badge says MIT
reject      cal-d        archived
reject      cal-e        licence AGPL-3.0-only, outside the allowed list
reject      cal-f        one open advisory against the latest version
```

cal-c's badge was not taken as its licence: it stays unverified until the
author adds a licence file. cal-a and cal-b were inspected in a scratch
project: cal-a passed keyboard navigation and supports locale formats; cal-b
needed a patch for focus handling. Both went to dependency-selection with the
notes, cal-a first. Nothing from either was copied into the salon's code
during discovery.
