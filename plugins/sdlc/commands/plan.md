---
description: "Turns a request into updated product documents, roadmap tasks, and tickets for /orchestrate to build. Use when a feature or change needs planning before any code is written."
argument-hint: "[feature or change to plan]"
disable-model-invocation: true
---

# Plan

Turn the request below into **product documents and work items**: an interview that settles the open decisions, an updated PRD and design doc, new roadmap tasks, and one ticket per task. You write documents here. You do not write code.

Request: $ARGUMENTS

This is the intake path. `/prd` writes the PRD, `/design` writes the design doc, and `/orchestrate` builds a task that is already on the roadmap — but nothing turned a request into those tasks, so the roadmap had to be filled by hand before any pipeline had something to pick. `/plan` is that missing step, and it stops exactly where `/orchestrate` starts.

**Load these skills before you write anything**, each once, and follow it — namespaced here as `sdlc:<name>`:

| Skill | What it holds |
| --- | --- |
| **`sdlc-structure`** | Where the project and the work root are, and how each destination writes a document |
| **`ticket-board`** | The epic that numbers a ticket, the roadmap's shape, and the ticket's own shape |
| **`glossary`** | The product's terms — where each one is defined, and how a document links it |
| **`diagrams`** | A diagram of a shape — how one is drawn, and how a document references it |
| **`technical-writing`** | Every sentence you write, in a document or to the user |

One more skill runs the interview, and it is not this plugin's: **`mattpocock-skills:grilling`**, the skill `/grill-me` hands to. Load it at Stage 3, not before — it is how you put the decisions to the user. When it is not installed, run the interview the way Stage 3 describes it: the rounds, the format, and the stop condition are all there.

The documents sit where `sdlc-structure` lays them out. The **framework root** holds `glossary.md`, `features/<feature>/<feature>.feature.md`, `features/<feature>/<subject>.design.md`, `designs/<subject>.design.md`, `diagrams/<name>.excalidraw.md`, and the tickets in `work/backlog/<CODE>-<NNN>-<slug>.md`. The **project** holds `prd.md` and `roadmap.md`. `sdlc-structure` resolves both, and every path below resolves against the one that holds it.

**A ticket names its repositories by registry code, in `repositories`** — never a path. Write the codes when the registry has one candidate, or when the design doc settles which repository holds the surface the work lands on; otherwise leave `repositories: []`, and the run that builds the ticket has the `repo-resolver` agent fill it. Either way, write the ticket's text about the product, and name the surface the work lands on in the words the design doc uses, so the resolution stays easy. When this session is vault-rooted and the code matters to the research, pass the candidate repositories to the interviewer as absolute paths, and check the session can read them. **Every ticket this command writes starts in `work/backlog/`**, because no work has started on it. When the framework root is on an older shape — design docs directly in the project, or tickets in `tickets/todo/` or a flat `tickets/` folder — write into the shape it already has; `sdlc-structure` says how each older shape reads, and `/setup` migrates it.

## Architecture: you write, one agent researches

Everything here runs **in the main loop, with you**. The documents carry the product's own voice, and only you can ask the user a question. One agent runs beside you: `sdlc:feature-interviewer`, which reads the product docs, explores the codebase, and researches the topic on the web. Spawn it in the **same tool block** as your own first reads — you need the same documents it does, and its web round-trips then cost no wall-clock.

```
  YOU (main loop)
  ─────────────────────────
  resolve request ─┬─ Agent(feature-interviewer) ──┐  concurrent
                   └─ read prd / design / roadmap ─┤
  grilling rounds (settle decisions) ◄─────────────┘
  change proposal ─► approval ─► PRD ─► design ─► roadmap ─► tickets ─► report
```

## Everything here is read by a person

`technical-writing` governs every word the user sees and every line you write into a document: each question, the change proposal, the PRD and design edits, each ticket, and the report. The `prd-doc`, `design-doc`, and `ticket-board` skills say *what belongs in* each document; `technical-writing` says *how each sentence reads*. It governs prose only — IDs, file paths, status values, and anchor codes stay exact.

## Workflow

### 1. Resolve the request

- **Nothing given** → ask what to plan. Do not guess.
- **A description** → use it as-is.
- **A file path** (a note, an issue export, a meeting transcript) → read it and use it as the request.

**Hand off when the request does not need documents.** A fix, a rename, or a change that leaves what the product does unchanged needs no PRD edit and no ticket — name `/code` and stop. A single well-understood task already on the roadmap belongs to `/orchestrate`. Name the command and the reason in one line, then stop.

Plan **one request per run.** When the request is really several unrelated features, say so, plan the one the user names, and stop.

### 2. Check the documents exist

This stage only reads. Nothing is written before the Stage 4 approval, so a missing file is recorded here and created in Stage 5.

- **No project, and no product docs at the repository root** → name `/setup` and stop. Planning into a product with no PRD invents the product instead of extending it.
- **The project exists but one document is missing** → note it, so the Stage 4 proposal lists it as created from the stub headings `/setup` writes. A missing PRD is handled the same way.
- **The PRD is missing, or is a stub with its placeholder lines unfilled** → the Stage 4 proposal says which sections this request will fill, Stage 5 fills only those, and the report names `/prd` as the way to write the rest. Do not invent a whole product around one request.

### 3. Interview, and read the documents while it runs

Issue **both calls in one tool block**:

```
Agent(subagent_type: "sdlc:feature-interviewer",
      prompt: the request + any acceptance criteria it already carries
              + "No ticket exists yet — this is the planning pass that writes one.
                 Say where the request extends or contradicts the PRD and the design doc,
                 because the document update follows your brief.")
```

...and read `glossary.md`, `prd.md`, the feature notes in `features/` this request touches, the design docs in those feature folders and in `designs/`, and `roadmap.md` yourself. You need five things the interviewer will not hand you: the product's vocabulary, the features this request touches and the codes they already own, the parts and surfaces it changes, the roadmap's epics and the numbering inside each of them, and the existing tasks the request duplicates or depends on.

The brief comes back as *Understanding*, *What already exists*, *Research findings*, *Open decisions*, *Assumptions*, and *Out of scope*. A turn with no brief → ask again. Nothing returned → `human_required`: report that and stop before writing any file.

**Grill the user on the decisions yourself** — a subagent cannot ask. Load the **`grilling`** skill and follow it. The brief seeds its design tree:

- **Every open decision is a node**, and the interviewer's recommended option is your recommended answer. Where one decision only makes sense once another is settled, it hangs below that one.
- **Every assumption is a node too**, put to the user for confirmation in the first round. A rejected assumption becomes a decision.
- **Ask the whole frontier in one round, with `AskUserQuestion`**, so the user picks an option instead of typing an answer. This replaces the prose format the `grilling` skill gives; its tree, its rounds, and its stop condition still hold.
  - **One question per decision**, up to 4 per call. A frontier wider than 4 takes several calls in the round, the decisions the others hang on first.
  - **2–4 options per question**, each a real answer, never "Other" — the tool adds that. Your recommended answer is the first option, its label ending in "(Recommended)". Each option's description carries what choosing it costs and what it rules out, because the label alone does not.
  - **The question text carries the context** a person needs to choose: what the decision settles and why it is open, in a sentence or two.
  - **The assumptions go in one question**: list them in the question text, with the options **All hold (Recommended)** and **Some need changing**. When the user picks the second, the note or the "Other" answer says which, and each one it names becomes a decision in the next round.
  - Wait for the answers, recompute the frontier, and ask the next round.
  - **No `AskUserQuestion` tool** (a Codex session) → ask in prose, in the format the skill gives: `❓ **Q1** - **<title>**: <question and its options>`, then `➡️ <recommended answer>`, a rule between questions.
- **Facts are not questions.** When a node needs a fact from the code or the documents, look it up, or send it to the interviewer with `SendMessage` — never ask the user. Ask the rest of the frontier while it runs.
- **Stop when the frontier is empty** and the user confirms the shared understanding. Zero open decisions is a good brief, not a broken one: one round that confirms the assumptions is the whole interview.

Resume the interviewer with `SendMessage` for a fact the grilling needs, or when an answer changes the feature enough that its research no longer covers it. Never re-spawn it.

### 4. Propose the change, and wait for a yes

One gate, before you write any file:

```markdown
## Plan: [feature]

**PRD** — [section] — [what changes]  (or: no change)
**Features** — [`features/<feature>/<feature>.feature.md`] — [opened, or what changed]  (or: no change)
**Design docs** — [the doc's path] — [what changes]  (or: no change)

**Epic** — [CODE] — [epic name] — [existing, or new]

**Roadmap**

| ID | Task | Priority | Depends on | Delivers |
| --- | --- | --- | --- | --- |
| [CODE-NNN] | [title] | [Critical/High/Medium/Low] | [IDs or —] | [one line] |

Tickets: one per row, in `work/backlog/`.
```

Then ask with one `AskUserQuestion` call — "Write these documents and tickets?" — with **Proceed (Recommended)**, **Adjust** (the user says what in the note or the "Other" answer), and **Cancel**. Without the tool, end the proposal with `Proceed? (yes / adjust / cancel)` and wait.

How to break the work down:

- **One task per shippable outcome** — something a person can check when it lands. Not a layer, not a file, not "the backend part".
- **Size each task for a single `/orchestrate` run.** A task you cannot state in a few lines is two tasks.
- **Order by dependency.** A task's dependencies sit above it, and name only other tasks that are still on the roadmap. Work that is already done is not a dependency — the roadmap holds no finished task to point at.
- **Give each task a priority** — `Critical`, `High`, `Medium`, or `Low`. Default to `Medium` unless the request or the interview names urgency or an explicit deadline; state the default in the breakdown table so the user can adjust it before approving. This is what `ticket-board` sorts the roadmap table by.
- **Put every task in one epic**, and name the epic before you number anything. Use the epic the request already belongs to when the roadmap has one; declare a new epic when it does not. `ticket-board` holds what an epic code looks like, how the numbering restarts inside it, where the next free number comes from, and why an existing ID is never renumbered or reused.
- **A pending task the request changes is updated in place**, not duplicated. When the request changes work that is already finished, add a new task: the roadmap no longer holds the finished one, and its ticket in `work/done/` stays as it was written.

Wait for approval. Adjust and re-present as many times as the user asks.

### 5. Write the documents

First create each file Stage 2 noted as missing, from the stub headings `/setup` writes. Then write in this order, so each document takes its vocabulary from the one before it. Each skill named
below is namespaced here (`sdlc:prd-doc`, `sdlc:design-doc`, `sdlc:ticket-board`) — load it before you
write the document it governs, and follow it. Do not restate its rules from memory.

**PRD** — load the **`prd-doc`** skill and follow it. Fold the request into the existing sections in place, as the current truth, and keep the document whole. It stays product-only: no ticket ID, no roadmap reference, no library name, no file path. **It stays high level**, as the `prd-doc` skill's *Altitude* section says: a request usually changes what an area does for its users in a sentence or two, and everything about how it works goes into the design doc instead. When the request changes no area's purpose, the PRD gets no change. The decisions from the interview live in the tickets, not here. Bump `updated`.

**Features** — whenever the request adds something a customer can name, or changes the state of something they already can. Load the **`feature-folder`** skill and follow it: one folder per feature, one `<feature>.feature.md` feature note, and the code that feature's epic and tickets take. Open the feature **before** you write its design doc or its first ticket, so both have an owner. A request that only changes how an existing feature works updates that feature's note and opens nothing.

**Design docs** — only when the request changes how a part, a flow, or a surface works. Load the **`design-doc`** skill and follow it: one file per subject, in the feature's folder when it belongs to one feature and in `designs/` when it underpins every feature, the per-subject pattern (structure → behavior → states → variation and limits), the structural altitude, no tickets and no code references. Update the doc whose subject the request touches, and start a new one only for a subject that has none. Bump `updated` on each file you touch.

**Roadmap** — the epic goes in the roadmap of every project its feature's `projects` property names. Follow the **`ticket-board`** skill's roadmap rules: one row per task and nothing else, the row cited by ticket file name, a `Priority` cell carrying what the approved breakdown gave the task, and a `Depends on` cell holding the blockers that are not finished yet. Insert the approved rows into their epic's table at their sorted position, not appended at the bottom — `ticket-board` gives the order, in which a dependency beats priority and a blocker carries the urgency of what waits on it — with status `⬜ **Pending**`, matching the file's existing style; a new epic gets a new section at the end of the file, with its `**Feature**:` link and one sentence on what it delivers. Once every ticket is written, `${CLAUDE_PLUGIN_ROOT}/scripts/build-roadmap.py --check` confirms the rows you wrote match the tickets you wrote; run the same script without `--check` to fix them rather than re-sorting by hand. **Touch no other epic's section**, so a branch planning a different feature changes different lines. Bump `updated`. **Never write any status other than pending**: in-progress belongs to whoever builds the task, and a completed task is deleted from the file rather than marked.

**Tickets** — write one per row into `work/backlog/`, named `<CODE>-<NNN>-<slug>.md`, from the **`ticket-board`** skill's ticket template, and follow its ticket guidelines. The template lives in the skill, never in `work/`:

- **What, not how.** No file paths, no component or module names, no library names, no schema detail — those are the planner's job inside `/orchestrate`.
- **The `Decisions` section is the one exception**, and the reason this command runs an interview: record each settled choice as a fixed constraint, one line with its rationale. A library chosen in the interview is named here, and nowhere else.
- **Acceptance criteria are observable outcomes**, and they match what the approved breakdown said the task delivers. The ticket is the only place they are written — the roadmap row does not repeat them.
- **The properties put the ticket at the start of the board.** `status` is `backlog`, so the file goes in `work/backlog/`. There is no `assigned` and no `claimed`, because nobody holds it. `createdAt` and `updatedAt` are both now, read with `date "+%Y-%m-%dT%H:%M"`. `feature` links the feature note whose code the ID starts with. **`priority`** is what the approved breakdown table gave the task — the same value as its roadmap row. `repositories` is as above. Every property is frontmatter, in every destination, and a ticket carries no `type`, `id`, `epic`, or `tags`: its name, its bucket, and its `feature` say those.
- **`depends_on` is the ticket's own property, and it is where the dependency belongs.** Write every ID the approved breakdown put in that task's `Depends on` column, as a list of bare IDs; `[]` means it waits on nothing. The roadmap row shows only the subset that is not finished yet, and it is computed from this field, so a dependency that exists only in a row is a dependency the board will lose. `sdlc-structure` holds why these are IDs and not wikilinks.
- **Write no worklog.** A ticket gets one beside it in the step that starts the work and moves it into `in-progress/`, which is an orchestrator's job, not this command's.
- **`related` links the design docs the ticket builds, and nothing else.** The feature has its own property and a dependency has `depends_on`, so neither appears here again. The ticket has no Related section in its body, and the link runs ticket → design doc, never back.
- **Never overwrite an existing ticket file.** Check all three buckets for the ID before you write, because a finished ticket sits in `work/done/`. A name collision means the number is wrong — take the next free one in that epic.

### 6. Report

```markdown
## Planned: [feature]

[One or two sentences: what the feature is, and what a person can do once it ships.]

### Documents
- Updated: [paths — and the sections that changed]
- Created: [paths]

### Tasks added
Epic: [CODE] — [epic name] ([new], or the section it joined)
- [ID] — [title] · [Priority] (depends on: [IDs or none])

### Decisions recorded
- [decision] → [chosen option]

### Still open (if any)
- [question the user deferred, and what it blocks]

Next: `/orchestrate` picks up [first ID].
```

Do not run `/orchestrate` yourself. Name it and stop.

## Rules

- **Documents only.** No code, and no implementation plan — the planner inside `/orchestrate` decides how the work is done.
- **Interview before you write.** Every request that reaches Stage 3 gets one; a request too small to interview was handed to `/code` in Stage 1.
- **Never write a file before the user approves the breakdown.**
- **Statuses stay at the start** — pending in the roadmap, `backlog` and unassigned in the ticket, and the ticket file in `work/backlog/`. This command never marks progress, never assigns or claims a ticket, never writes a worklog, and never moves a ticket out of `work/backlog/`.
- **The link runs one way.** A ticket cites its feature and may cite a PRD area code; the PRD, the feature note, and the design doc never cite a ticket, an ID, an epic, or a roadmap row.
- **Reuse the product's words** from the PRD for every domain term, in every document you touch — a second name for the same thing is how two documents start disagreeing.
- **Never renumber or overwrite** an existing row, ID, or ticket.
- **Hand off when the request needs code rather than documents** — name `/code`, `/orchestrate-quick`, or `/orchestrate`, and why.
