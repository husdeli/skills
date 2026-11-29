# The worklog's entries

How a worklog is created, what an entry holds, and the test record a later ticket reads.

**Create it in the step that starts the ticket**, from [the worklog
template](../assets/worklog-template.md). A resumed ticket keeps its worklog, and the entry is
appended. **Never delete it**: the finished ticket and its worklog together are the record.

**One entry per stage that landed**, appended at the end of the file:

```markdown
## 2026-10-09 14:12 — coding · implement

- Put the retry in the HTTP wrapper, not in each caller — the policy is inherited, not repeated.
- Left the cache out, which the plan left open: the endpoint already sits behind the CDN.
```

The header carries the local date and time, the role whose work it records, and the stage. The run's
own entries name the orchestrator's claim: `orchestrate-2 · start`, `orchestrate-2 · done`.

- **Decisions and outcomes only** — what was chosen, and what it beat. One line each.
- **The opening entry names the ticket, the work root with the evidence that settled it, and the
  end-to-end decision.** The ticket's `repositories` says where it was built; this entry says why.
  `sdlc-structure` holds how the work root is resolved.
- **Only what a later reader cannot get elsewhere.** Never the plan in full, never code, never a
  restatement of the ticket, and never pasted command output — name the command and its result.
- **A stage that decided nothing still gets one line**: what ran, and what came back.
- **Never rewrite or delete an earlier entry.** A decision that turns out wrong becomes a new entry
  that says so.

**A `test-writer · tests` entry ends with its test record**, the one block of data a worklog holds,
because the feature's later tickets run their tests from it. Copy `testFiles`, `command`,
`e2eCommand`, and each case's `id`, `file`, and `command` from the test writer's block; add the work
root's registry code, or `""` with no registry, and each case's `type` from the test plan:

````markdown
## 2026-10-09 13:40 — test-writer · tests

- One unit case, on the add path the cart had no test for.

```json
{"workRoot": "acme-api", "testFiles": {"created": ["src/cart.test.ts"], "modified": [], "deleted": []},
 "command": "bun test src/cart.test.ts", "e2eCommand": "",
 "cases": [{"id": "T1", "file": "src/cart.test.ts", "command": "bun test src/cart.test.ts -t adds", "type": "unit"}]}
```
````

A later entry overrides an earlier case with the same `id`, and a file it lists under `deleted` drops
every case in it.
