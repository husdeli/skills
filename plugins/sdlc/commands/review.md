---
description: "Reviews existing code (the working tree, a branch, a ticket, or files) with the code-reviewer agent; the coding agent applies every issue, or none with `report`. Use when the user asks for a code review."
argument-hint: "[what to review — nothing, a path, a branch, a ticket ID] [report]"
---

# Review

Hand the target below to the **`code-reviewer` agent**, report its verdict, and have the **`coding` agent** apply every issue it raised. The reviewer reaches the verdict and the coding agent changes the code; you resolve the target, spawn them, and relay what they found and did.

Target: $ARGUMENTS

This is the code gate on its own. Both orchestrators already review the code with the same `code-reviewer` agent before they finish a ticket, so use `/review` for code that never went through one: a change `/code` made, work you wrote by hand, a branch someone else pushed, a ticket you want checked before you open a pull request.

The reviewer reads the code itself and loads the plugin's skills itself — `clean-fullstack-architecture`, `ts-clean`, `react-clean`, `react-animations`, `design-system-rules`, `clean-tanstack-start`. Leave those rules out of the prompt: its own definition already holds them.

**Load two skills before you spawn anything**, namespaced here as `sdlc:<name>`: **`agent-pipeline`** for how to spawn, resume, and read the agent's JSON block, and **`technical-writing`** for the report. Add **`sdlc-structure`** and **`ticket-board`** when the target is a ticket, and **`sdlc-structure`** whenever this session is not standing in the repository that holds the code.

**Name the work root in the prompt.** A working tree, a branch, and a file path all belong to one repository. In a session started inside it, that is the working directory. In a session started in an Obsidian vault, resolve the work root as `sdlc-structure` says — from the ticket under review, or from the registry when the user names the repository — and pass it to the reviewer as an absolute path, so every `git diff` it runs is the right tree's.

## Workflow

### 1. Resolve the target

`$ARGUMENTS` may name what to review, may end with the word `report` or `fix`, and may be empty. Strip that word first. `report` is a flag: review and change no code, see Stage 4. `fix` is the default and changes nothing. A user who asks in words for a read only, such as "just look" or "don't change anything", sets the `report` flag too.

- **Nothing given** → review the uncommitted changes. Run `git -C <work root> status --porcelain` yourself: when the tree is dirty, the target is the working tree against `HEAD`, untracked files included. When it is clean, the target is this branch against the default branch, and say in one line which comparison you chose.
- **A path** (a file or a directory) → review those files as they stand.
- **A branch, a commit, or a range** → review that diff.
- **A ticket ID or ticket path** → find the ticket by its ID as `ticket-board` says, in the project `sdlc-structure` resolves. Read it, and review the current change with the ticket's acceptance criteria as the standard.

Derive acceptance criteria from the ticket when there is one. Otherwise take them from the change itself — the commit messages and the code — and state in one line what you took them to be.

Say what you are about to review in one line, then review it. Go straight to it. In the same line, say whether the coding agent will apply what the review finds.

### 2. Spawn the code reviewer

Spawn it **once** and keep the id:

```
Agent(subagent_type: "sdlc:code-reviewer", model: "opus",
      prompt: the resolved target (the exact git range or file list) + acceptance criteria
              + the ticket text when there is one
              + "No plan and no verification results come with this review — the code and the
                 criteria above are the whole brief. Read the code yourself.")
```

It ends its turn with one `json` block, its shape in the agent definition. Act on the block as `agent-pipeline` says:

- `human_required` — nothing returned → report that the agent returned no usable result, and stop.
- `APPROVED` with an empty `issues` list → report the approval, then Stage 5.
- `APPROVED` with minor issues, or `CHANGES_REQUESTED` → report them, then Stage 4, then Stage 5.

### 3. Report

Load the **`technical-writing`** skill (namespaced here as `sdlc:technical-writing`) before you write the report, and follow it for every sentence. It governs prose only — paths, identifiers, quoted code, and the verdict keywords stay exact.

The user did not see the agent's turn, so give them the verdict and the defects in your own words:

```markdown
**[APPROVED | CHANGES_REQUESTED]** — [one sentence: what the change does, and what stands in its way.]

### Blocking (critical / major)
- `path:line` — [problem]. [What to do instead.]

### Non-blocking (minor)
- `path:line` — [problem]. [What to do instead.]

### Reviewed
- [the git range or the file list] — [N] files
```

Drop a section that is empty. A `CHANGES_REQUESTED` verdict leads the first line as a verdict: this code needs work before it ships.

This command runs **no verification**. Nobody ran the tests, the lint, or the typecheck here. Say so in the last line whenever you report on code that skipped a verify stage, and name `/orchestrate-quick` as the way to get the full gate.

### 4. The coding agent applies the issues

Hand **every** issue, the minor ones included, to the coding agent, and ask for no approval. **Change no code, and go to Stage 5, when one of these is true**:

- The `report` flag is set.
- The reviewed code is not what is checked out in the work root: another branch, or a commit or range that does not end at `HEAD`. Never switch branches to apply a fix. Name the checkout that would let it run.
- Another run is building there: the ticket under review carries a `claimed` value, or another claimed ticket's worklog names this checkout.

Say in the report which one held, and that the issues are not applied. A later ask from the user runs this stage, except while another run holds the checkout.

```
Agent(subagent_type: "sdlc:coding",
      prompt: every issue, each with its severity, file, line, problem, and suggestion
              + the work root + the review target + the acceptance criteria
              + "Fix ONLY these issues, and leave every other behavior exactly as it is. Decline a
                 minor one only for a reason your definition allows, in declined.")
```

Nothing returned, or non-empty `blockers`, is `human_required`: report it and stop. Otherwise re-review by resuming the **same** reviewer: `SendMessage(reviewerId, "Re-review the fix below; judge each prior issue as fixed or still open." + the coding agent's summary + declined)`. Repeat until it returns `APPROVED` with no minor issue open but the declined ones. Report each declined issue with its reason, and each of the agent's `recommendations`. When the fix is stuck, as `agent-pipeline` defines it, that is `human_required`: report what is left and stop.

**Write the notes the coding agent reported**, when its latest block carries any. A note is not the board, so this command writes it: run `create-note.py` as `agent-pipeline` says, with `--run review`, and `--ticket` when the target was a ticket, else `--feature` when the target names a feature. With neither, show the notes in full. Name each note file under *Needs a person* when you report the fix.

**Commit nothing.** The fix stays uncommitted in the work root for the user to read. After it, report the final verdict, what was applied, each file changed, and what the agent's self-check showed.

### 5. Record it on the ticket, when you reviewed one

**When the target was a ticket that has a worklog beside it** — the **`ticket-board`** skill holds
the file's shape — append one entry: the verdict, the issues, and what the fix changed and declined
when Stage 4 ran.

```markdown
## 2026-09-27 15:40 — code-reviewer · review

- CHANGES_REQUESTED: two server functions read the session without authenticating it.
- Both fixed, re-review returned APPROVED. Nobody ran the suite.
```

Sign it with the agent whose verdict it carries, `code-reviewer`. **Create no worklog, write no
status, and touch no assignee** — this command does not own the board. With no ticket, or no
worklog beside it, there is nothing to write.

## Rules

- **The reviewer reviews and the coding agent fixes.** You resolve the target, spawn them, and report.
- **Keep the prompt thin.** The checklist, the skills, and the severity rules live in the agent definition.
- **Spawn once, resume with `SendMessage`** — `agent-pipeline` holds the mechanics. Fix until approved with every issue applied or declined, or `human_required`.
- **Report the verdict first.** A blocking issue leads the first line.
- **The coding agent applies every issue by default.** You edit no code yourself. Only Stage 4's three exceptions leave an issue unapplied.
- **Name every gating command that nobody ran.** Unverified code reaches the user as unverified code.
- **The board rule is Stage 5's**: this command writes to a worklog only when one already exists, and never a status or an assignee.
