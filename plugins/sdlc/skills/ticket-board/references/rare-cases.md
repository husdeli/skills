# Rare cases

A board or roadmap on an older shape, a ticket a person returns to the backlog, and a dead run's claims.

## Older shapes

**A framework root on an older shape keeps its tickets where they are.** `tickets/todo/`,
`tickets/in-progress/`, and `tickets/done/` are read as the three buckets, and a flat `tickets/`
folder as a board whose status property alone carries the state. Never build the buckets around
tickets already in flight; name the setup entry point as the way to migrate.

**An older roadmap may hold finished rows or a `###` detail section per task.** Read it as it is,
and name the setup entry point as the way to clean it up.

## Returning a ticket to the backlog

**Only a person returns a ticket to `backlog`**, when work on it stops and nobody should resume it
yet. In one step: **`status`** → `backlog`, remove `assigned`, `claimed`, and `blocked_by`,
**`updatedAt`** → now, move the ticket to `work/backlog/`, set the row to `⬜ **Pending**`, and
append a worklog entry saying why. The worklog moves with the ticket and is never deleted, so it is
the one worklog `backlog/` may hold; the next run that starts the ticket appends to it.

## A run that dies without exiting

**A run that dies without exiting** — a crash, a closed laptop — leaves its claims behind.
`run-roadmap.sh` stops its own dead tickets itself. For any other, `board.py recover` treats a claim
as dead when its `claimedAt`, and the heartbeat a launcher keeps in `.runs/.live/<run>`, are both
older than `--stale-hours` (24 by default): it stops that run's in-flight tickets as `blocked`, with
a `blocked_by` line saying so, and releases its other claims. A claim with no `claimedAt` is never
treated as dead; a person removes it.
