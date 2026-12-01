# The review follow-up ticket

What the ticket `board.py follow-up` writes is called, holds, and how it is built.

- **It is named `<CODE>-<NNN>-review-follow-ups.md`**, numbered like any ticket of the epic, and
  titled *Review follow-ups*. It sits in `backlog/` with `priority: Low`, `depends_on: []`, the
  finished ticket's `feature` and `repositories`, and `follows_up` naming every ticket it carries
  issues from.
- **Each issue is one acceptance criterion**: its title, its file and line, the problem, the
  suggested fix, and the ticket, the review focus when a reviewer raised it, and the reason it was left. It is the one kind of ticket
  that names files, because each issue was raised on code that exists.
- **Leftovers gather in one ticket.** They append to the epic's follow-up ticket while it sits in
  `backlog/`, unclaimed or claimed by the run filing them. Once a run starts it, or another run
  claims it, the next leftovers open a new one.
- **`Low` and numbered last, it sorts to the bottom of its epic**, so a roadmap run builds it after
  the feature's other tickets, when no later ticket will move the code it names.
- **It is planned and built like any ticket.** An issue whose code has changed or gone is met by the
  plan saying so. Its own leftovers are never filed again; they stay in its closing worklog entry.
