# Changelog

All notable changes to the **sdlc** plugin (named **clean-architecture** before 0.39.0) are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.76.0] - 2026-12-02

### Fixed

- **Agents' recommendations are applied before a run stops**, instead of only being reported.
  - A plan approved with minor issues goes back to the planner, which applies each one or declines it
    with a reason. Those issues were never in the reviewer's block, so no agent received them.
  - The minor-fix pass repeats until every minor issue is fixed or declined, and a fix cycle for
    blocking issues carries the minor ones. It ran once, and filed what the re-review raised. "Larger
    than it is worth" is no longer a reason to decline, and an issue in a test becomes a test dispute.
  - The coding agent reports what it noticed outside the brief in a new `recommendations` field, which
    is filed in the review follow-up ticket. It used to stay in the summary.
  - Both reviewers put every issue in `issues`, on either verdict; their separate *Recommendations*
    section is gone.
  - `/code` applies a recommendation that is inside the request.

- **`/orchestrate-quick` runs the end-to-end cases the test writer wrote without asking.** The question,
  with its **No**, is asked only when none were written. It also accepts a ticket ID, which
  `/whats-next` already offered.
- **`/plan` writes nothing before the breakdown is approved.** Stage 2 notes a missing document, and
  Stage 5 creates it.
- **`/review` records a ticket's review** whether or not the fix stage ran.
- **`/whats-next` puts a blocked ticket in the bucket its test names**, and no longer says
  `/orchestrate` continues a ticket another run holds.
- **`/orchestrate` offers the first four candidates**, whatever the count.
- **`/run-roadmap` says in every place that a rejected commit keeps its code** for a person, where the
  general rule discards it, and that the run's claims are released. The behavior is the design's.
- **`features/`, `designs/`, and the glossary sit in the framework root** in `/design`,
  `/business-plan`, `/setup`, and three agents, which placed them in the project.
- **`/review-text` shows a rule code that exists**, and names both questions it may ask.
- **Codex maps `/prd` to `$prd-doc`**, the name the skill has had since 0.74.0.

### Changed

- **`/review` has the coding agent apply every issue by default**, the minor ones included, and
  re-reviews until it approves. `report` keeps it read-only. It also changes nothing when the reviewed
  code is not checked out, or when another run is building in the checkout. It commits nothing.
- **The three orchestrators share one copy** of where the documents and the code sit and how the
  roadmap is read, in the command preamble.
- **An agent's definition is the one place its model is named.** A spawn passes `model` only to
  override it.
- **`ticket-board` and `clean-fullstack-architecture` are under 500 lines**, with detail moved to
  `references/`.
- **Clearer triggers**: a mockup is how a screen looks and a design doc is how it behaves; `/feature`
  opens or updates a feature; `/orchestrate-quick` sends an unplanned fix to `/code`.
- **`/run-roadmap` numbers its selection stages 1.1 to 1.3.**

### Added

- **`tests/test_plugin_docs.py`** checks the commands, skills, references, and agents: `sdlc:` names,
  links, cited `board.py` subcommands, shared trigger clauses, description length, the commands that
  start only when typed, skill length, and that each Codex description matches its source.

## [0.75.0] - 2026-11-24

### Added

- **The minor-fix pass.** When every code reviewer approves and every check passes but a reviewer
  raised minor issues, the coding agent gets one turn at all of them, once per ticket. It fixes
  what it can within the plan without touching a test, and declines the rest in a new `declined`
  field of its block. When it changed a file, the feature's tests, every check, and every reviewer
  run again. Before this, minor issues went into the closing worklog entry and the report, and no
  agent ever fixed them. In unattended roadmap runs nobody read them, so they were lost.
- **The review follow-up ticket**, and `board.py follow-up` (board.py 1.2.0) to write it. The
  leftovers of the minor-fix pass are filed as acceptance criteria of the epic's one open
  `<CODE>-<NNN>-review-follow-ups.md`, a `Low` ticket in `backlog/` with a `follows_up` property.
  It sorts last in its epic. `/run-roadmap` claims it, so the run builds it before it leaves the
  feature. `/orchestrate` and `/orchestrate-quick` leave it for the person. A follow-up ticket's
  own leftovers are never filed, so one never spawns another. Five pytest cases cover it.

### Changed

- The reports of `/orchestrate`, `/orchestrate-quick`, and `/run-roadmap` name the follow-up ticket
  and the minor-fix pass's result in place of a "recommendations" list.

## [0.74.0] - 2026-11-19

Hardening for unattended runs, from the review in `reports/2026-11-18-sdlc-autonomy-review.md`.

### Added

- **Plugin hooks, `hooks/hooks.json` and `hooks/guard.py`**, hold each agent to what its definition
  says, instead of trusting it to remember. They act only inside an sdlc subagent; the main
  session and other plugins' agents are never touched, and a guard that cannot read its input lets
  the call through.
  - The read-only agents (both reviewers, the planners, `cto`, `repo-resolver`, `verify`,
    `feature-interviewer`) cannot Edit or Write.
  - `test-writer` may write test files, test configs, and package manifests only.
  - `coding` cannot change a file `test-writer` wrote in the same session — the fingerprint rule,
    now held before the edit lands.
  - No sdlc agent commits, pushes, resets, cleans, stashes, or passes `--no-verify`.
  - A subagent whose reply carries a ```json block that does not parse, or two of them, is sent back
    to re-emit one. A reply with no block passes, since pre-read and spec-only turns emit none.
- **`board.py stop`** makes the *Stopping without finishing* transition for a run that cannot make
  it itself, and **`board.py recover`** stops or releases the claims of runs that died without
  exiting, judged by `claimedAt` and the launcher's heartbeat.
- **`scripts/session-log.py`** reads a `claude -p` stream-json log: the `RUN-ROADMAP-RESULT` payload,
  decoded with a JSON parser, the cost, the turns, and how the session ended.
- **Tests and CI.** `tests/` holds 57 pytest cases: the board's claims (including six concurrent
  claimers with one winner), stop, recover, and the frontmatter editor; the launcher driven by a
  fake `claude` through every ending; and every hook rule. `.github/workflows/sdlc-tests.yml` runs
  them on Linux and macOS.

### Changed

- **`run-roadmap.sh` 3.0.0 bounds and recovers an unattended run.**
  - The default permission mode is `auto` with `--permission-prompts none`, not
    `bypassPermissions`.
  - `--timeout` defaults to 7200 seconds. The summary reports what the run spent.
  - A session that times out, is interrupted, or ends with no valid result line is
    stopped by the script: its code is saved on `refs/sdlc-wip/<run>/task-<n>` and the worktree
    cleaned, the ticket becomes `blocked` with the log's path, and the run's other claims are released.
  - A session's stdin is `/dev/null`, so a tool that reads the terminal can no longer hang the run.
  - The result is read from `--output-format stream-json`, the remaining count from the board, and a
    `completed` ticket's commit must be on the run branch.
  - The run number comes from `board.py next-run --reserve`, which holds it with a heartbeat file.
  - Logs go to `<framework root>/.runs/logs/`, not `TMPDIR`, with a plain-text `summary.txt`, and
    `--notify CMD` (or `SDLC_NOTIFY`) runs at every end.
  - A value option given without its value fails instead of looping forever; `--run` is checked
    strictly; a dirty worktree at preflight exits 3, as the help said.
- **Claims are locked and timestamped.** `board.py` writes `claimed` and `claimedAt` under
  `.runs/.board.lock`, checks every ticket before writing any, keeps a file's line endings, and
  `next-run` counts reserved run numbers.
- **Every script writes atomically** — `board.py`, `build-roadmap.py`, `create-note.py`, and
  `excalidraw_md.py` write a temporary file and rename it, so a kill never leaves half a ticket.
- **`/orchestrate-quick` runs the shared build stages.** `build-stages.md` now describes every stage
  once, with a *Modes* table for what quick does differently; quick handles the planner's
  `openQuestions`, and every command uses one set of stage names. The opening rules the three
  orchestrators repeated live once in `agent-pipeline`'s `references/command-preamble.md`.
- **Fixed contradictions between documents**: a blocker goes to the answerer before
  `human_required`; a stopped ticket has no `assigned`; the Codex port no longer aborts after a
  count; the README no longer claims a "three lost in a row" limit, that quick asks nothing, or that
  `/review` re-reviews once; `/code` loads `web-stack`; `ai-planning-workflow` records decisions in
  the ticket and defers UI agreement to the mockup skill.
- **`plan-reviewer` and `code-reviewer` default to `sonnet`**, the model every normal-risk spawn
  already used; high risk still asks for `opus`.
- **The README's command sections** are one to three sentences each, with a link to the command.
- **Five rule skills are renamed so they no longer share a name with a command**, which in Claude
  Code's single namespace made `sdlc:feature` resolve to one or the other: `business-plan` →
  `business-plan-doc`, `design-system` → `design-system-rules`, `feature` → `feature-folder`,
  `frontend-design` → `mockup-agreement`, `prd` → `prd-doc`. The commands keep their names. In
  Codex, the rule skills are now `$sdlc:feature-folder` and so on, and `$sdlc:design-system` is the
  command only.
- **Every skill, command, and agent description is rewritten** in the third person, in at most 250
  characters for skills and commands and 300 for agents, so the whole list fits the listing budget
  and none is dropped.
- **The file-type rule skills load by path**: `ts-clean`, `react-clean`, `react-animations`, and
  `clean-tanstack-start` carry `paths:` globs.
- **Commands with side effects start only when a person types them**: `run-roadmap`, `setup`,
  `orchestrate`, `orchestrate-quick`, `code`, and `plan` carry `disable-model-invocation: true`.
- **The plugin description** says what the plugin does now.

## [0.73.0] - 2026-11-15

### Added

- **`scripts/board.py`**, the board's bookkeeping as one script that prints JSON, so a pipeline no
  longer reads every ticket and every worklog to work it out. It reuses `build-roadmap.py`'s parser,
  and writes nothing but the `claimed` property:
  - `ready` — the ready tickets in roadmap order, each resume marked, and the work roots claimed
    builds hold; with `--features`, a roadmap run's candidate features, each cluster in build order
    with its next ticket, and what each excluded feature waits on.
  - `next-run`, `claim`, and `release` — the lowest free run number, a claim written and read back
    that removes what it wrote when one ticket is lost, and a run's claims removed without touching
    another run's.
  - `feature-tests` — the feature's tests, from the worklogs' test records, end-to-end cases left
    out, with `--work-root` skipping what another work root holds.
- **A `test-writer · tests` worklog entry ends with a test record**, a JSON block copied from the
  test writer's result: the work root's code, the files, and each case's command and type. It is
  what `feature-tests` reads. An older entry without one is returned as `unparsed`, to read by hand.

### Changed

- **`/orchestrate` and `/run-roadmap` share one copy of their stages.** Plan through Code review and
  full verification now live in `agent-pipeline`'s `references/build-stages.md`, written once with
  three slots each command fills: its claim, its work root, and its **answerer** — the user in
  `/orchestrate`, where a stuck stage is `human_required`, and the CTO in `/run-roadmap`, where it
  is a ruling. The commands keep only what is theirs: the pick, the start, the answerer, the finish,
  and the report. `/orchestrate` drops from 443 to 205 lines and `/run-roadmap` from 780 to 505,
  and the two can no longer drift apart. `/run-roadmap`'s stages after the build are renumbered
  3 to 8. `/orchestrate-quick` keeps its own pipeline.
- **The plan, the context pack, and the test plan go to agents by path.** The orchestrator writes
  each once to a run folder, `<framework root>/.runs/<claim>/`, which a `.gitignore` of `*` keeps
  out of git and every exit deletes, and sends the path instead of pasting the text into each of up
  to eight prompts. A revision overwrites the file, and a resumed agent is told to re-read it.
- `/orchestrate`, `/orchestrate-quick`, and `/run-roadmap` call `board.py` for the pick, the claim,
  the feature's tests, and the release, and apply the rules by hand only when `python3` is missing.

- **The code review and the full verification run at once** in `/orchestrate` and `/run-roadmap`,
  as they already did in `/orchestrate-quick`. The four reviewers and every check command go out in
  one tool block, and one fix message carries every blocking issue and every failed check. A
  ticket's wall-clock time loses the shorter of the two stages. `/run-roadmap`'s Stages 6 and 6.5
  are now one Stage 6.
- **Shorter skill descriptions.** Each description now says what the skill covers and when to load
  it; the rule lists ("Enforces …") stay in the body, where they already were. Seventeen skills and
  `/run-roadmap` drop from 16,761 to 10,260 characters in total, and `design-system`, at 1,115, is
  back under the 1,024-character limit. The skill listing has a budget, and over it the listing
  showed some sdlc skills with no description at all.

### Fixed

- **The Codex `$orchestrate`, `$orchestrate-quick`, and `$run-roadmap` entry points replace
  `${CLAUDE_PLUGIN_ROOT}`**, as `$setup` and `$stack` already did, so the scripts the commands call
  resolve in a Codex session.
- **`/run-roadmap`'s frontmatter did not parse.** Its `argument-hint` began with `[` unquoted, which
  YAML reads as a list and then rejects. Every command's `argument-hint` is now a quoted string.

- **A fix after an approval is reviewed again.** In every pipeline, a fix for a failed check — or,
  in `/orchestrate-quick`, a failed end-to-end run — went straight to `done` without a reviewer
  reading it. `agent-pipeline` now says an approval covers only the code it read: every fix goes
  back to every code reviewer, and one that approved judges only what the fix changed.
- **Leftover retry limits from 0.72.0 are gone**: the design's "a second miss aborts the run" and
  "one sharpen round", the pipeline diagrams' "one dispute round per ticket", and the Codex entry
  points' "limits".

## [0.72.0] - 2026-11-05

### Added

- **`react-animations` skill**, loaded by `react-clean`'s new Rule 7. An animation uses
  the lowest rung that meets it: CSS through Tailwind, then the UI library's own motion (Mantine's
  `transitionProps`, `Transition`, `Collapse`), then the platform (view transitions through the
  router, scroll-driven animations), then Motion — only for list exits, layout animation,
  gestures with physics, interruptible springs, or orchestration, with the reason named. No
  hand-rolled animation code, one animation library, `transform` and `opacity` only, reduced
  motion respected, and timing from theme tokens.
- **Animation is an optional `web-stack` layer**, defaulting to Motion. `/stack install` offers
  it, and `scripts/stack-install.py --with animation` proposes `motion` unless the project already
  has GSAP, React Spring, or `framer-motion`.
- **`design-system` skill**, loaded by `react-clean`'s new Rule 8 — the UI design layer, in three
  parts:
  - **Tokens.** Every color, spacing, radius, type, shadow, and motion value is a named token in
    one place. With the optional design-tokens layer that place is W3C DTCG-format JSON under
    `tokens/`, built by Style Dictionary into CSS variables, a Tailwind `@theme inline` block, the
    Mantine theme with a `cssVariablesResolver`, board data, and iOS, Android, or Flutter outputs
    for the platforms the product ships; without it, the Mantine theme. Three tiers — primitives
    (`blue-600`, `space-4`), semantic tokens named for intent (`color.bg.surface`,
    `color.text.muted`, `color.action.primary`), and optional component tokens
    (`button.primary.bg`) that alias semantic ones. Code and every agent use semantic tokens only,
    picked by name and a required `$description`, so dark mode or a second brand is a remap of
    semantic tokens that touches no component; the generated Tailwind theme drops the default
    palette so a primitive class does not compile. Committed outputs never edited by hand with a
    `tokens:check` that catches a stale build, no raw value or arbitrary Tailwind value, modes as
    token sets under the same names, and WCAG AA in every mode.
  - **Components.** The project's shared component first, then Mantine's, then a new shared
    component. Project-wide defaults go in `theme.components`, a feature component moves to the
    top level once a second feature needs it, and every shared component is listed in a
    `design-system.md` catalog at the work root — what it is for, and when not to use it — that
    every agent reads before building UI.
  - **The design board.** A Storybook apart from the app, on its own build and URL, that renders
    the catalog, every token from the token build, and every shared component in every variant and
    state, in light and dark, on the app's own theme. A new shared component lands with its
    stories, and `board:build` is a check command. The token pipeline and the board setup are in
    the skill's references.
- **`/design-system` command.** It reports the catalog, stories, tokens, and board against the
  skill, with every raw value and bypassed component it finds. `/design-system board` has the
  coding agent generate or refresh the board and draft catalog entries for the user to confirm,
  and never deploys it.
- **Design tokens and the design board are optional `web-stack` layers**, defaulting to Style
  Dictionary and Storybook. `/stack install` offers both: `scripts/stack-install.py --with tokens`
  proposes `style-dictionary` unless the project has Terrazzo, Cobalt UI, or Theo, and `--with
  board` proposes Storybook with its docs and a11y addons unless the project has Ladle, React
  Cosmos, or Styleguidist.

### Changed

- **No pipeline has a retry limit, and `human_required` is the only stop.** `/orchestrate`,
  `/orchestrate-quick`, `/run-roadmap`, `/code`, and `/review` loop each gate until it passes, with
  no count on plan revisions, planner questions, sharpen turns, fix cycles, dispute rounds, claim
  attempts, or CTO rulings. A run stops on a question only a person can settle, a blocker, a dead
  agent, a fix that is stuck, or wrong ground. **Breaking:**
  - The outcomes `escalate`, `aborted`, `deferred`, `handed-back`, `stop-run`, and `blocked` become
    `human_required`, and `no-work` now means the roadmap is empty.
  - The CTO's `handBack` becomes `humanRequired`, its `escalation` request becomes `ruling`, and
    its `defer` and `stop-run` rulings are gone.
  - The test planner's `escalate` ruling becomes `spec-question`.
  - `run-roadmap.sh --timeout` now defaults to no limit, so `--max` and `--timeout` are the only
    bounds on what an unattended run spends.
- **The coding, code-reviewer, and plan-reviewer agents load `react-animations`** for any
  animation. The reviewers flag hand-rolled animation code and an animation planned on Motion
  where CSS or the UI library meets it.
- **The coding, code-reviewer, plan-reviewer, and implementation-planner agents load
  `design-system`** for any UI. The planner names the catalog components each UI work item builds
  on; the reviewers flag a bypassed or duplicated catalog component, a shared component without
  its catalog entry and stories, a raw value or primitive token in code, a hand-edited generated
  file, and a token defined in two themes. `frontend-design` builds mockups from the catalog.
- **`web-stack` Rule 3 points at `design-system`**: with the layer, the Mantine and Tailwind themes
  are both generated from the token JSON; without it, the Mantine theme stays the one place.
  `react-animations` takes its timing from the `motion.*` tokens, and the
  `clean-fullstack-architecture` styling example names semantic tokens instead of a raw palette.
- **The README's counts** now match the plugin: seventeen commands and twenty-two skills.

## [0.71.0] - 2026-10-24

### Added

- **`/stack install`.** Asks which optional layers the project needs, runs the new
  `scripts/stack-install.py` for the exact install commands in the project's package manager,
  shows them, and runs them on one yes. It skips a layer the project fills with another library,
  reports a layer with two libraries as a conflict, and names the wiring left for `/code`.

### Changed

- **`/plan` asks its questions with `AskUserQuestion`.** Each open decision is a question whose
  options the user picks from, the recommended one first, each option's cost in its description;
  the assumptions are confirmed in one question, and the change proposal's approval is one more.
  A session without the tool still asks in prose.
- **Auth, the database, forms, and end-to-end tests are optional layers in `web-stack`.** They are
  added only when the product needs them, and auth brings the database with it.

## [0.70.0] - 2026-10-24

### Added

- **`web-stack` skill.** The default stack for a web project: TanStack Start, TanStack Query,
  TanStack Form, Zod, Mantine with Tailwind CSS, Postgres through Drizzle, Better Auth, Bun,
  Vitest, Playwright, and Biome. The project's existing library for a layer wins, the default
  fills an empty layer, and a library outside both is a decision. It carries the integration
  rules for Mantine and Tailwind, one Zod schema from form to server, Drizzle migrations, Better
  Auth sessions, and Bun with Vitest.
- **`/stack` command** (`$sdlc:stack` in Codex). Reports a repository's stack against the
  default, one row per layer, and lists each conflict and broken integration rule. Writes nothing.

### Changed

- **The coding, planner, plan-reviewer, code-reviewer, and feature-interviewer agents load
  `web-stack`** when a change adds a dependency or a layer. The interviewer treats the default for
  an empty layer as an assumption rather than a question.
- **`clean-fullstack-architecture`'s styling order** starts with the component library's own
  props, then Tailwind, then CSS modules. CSS-in-JS is no longer a recommended approach, and
  design tokens live in the component library's theme.
- **The README's counts** now match the plugin: sixteen commands, ten agents, twenty skills.

## [0.69.0] - 2026-10-20

### Changed

- **`/run-roadmap` runs one end-to-end suite**, as `/orchestrate` does: the project's own, or the
  one the test writer stood up when the project had none — never both.
- **A failed documents commit in `/run-roadmap` is outcome `blocked`.** The ticket and its landed
  code commit stay as they are, and the framework root's changes are left for a person.
- **The roadmap-run diagram** gains the preflight step and shows the code committed before the
  ticket finishes, with an end that needs a person for a rejected code commit and a failed
  documents commit. **The workflow diagram's** last step finishes the ticket and writes its notes.
- **A project is named by its project note.** `build-roadmap.py` 2.1.0 and `run-roadmap.sh` match
  a project by the `name` in a `type: project` note, and fall back to the folder name only when no
  such note exists. `build-roadmap.py` leaves a `done` project out unless it is named.
- **`/whats-next` judges readiness from the ticket**, not the roadmap row's `Depends on` cell.
- **`/review` writes the notes** its fix turn reports, as `/code` does.
- **`/setup` moves with `git mv` only inside a git working tree** in every migration, and offers to
  move a project's own glossary into the framework root's.
- **The `feature` skill** names `/code` and `/review` as note writers, and leaves opening the epic
  to `/plan`. `ticket-board` marks `depends_on` required and says a ticket carries no repository
  *path*. Competitor notes are `<slug>.md` everywhere.
- **The design docs describe the plugin as it runs today.** `workflow.design.md` covers
  `/orchestrate-quick`'s real differences, the notes a run writes, the `verify` and
  `feature-interviewer` agents, `/code` and `/review`, and the roadmap run's preflight, result
  line, and launcher, with a caps table per command. `project-structure.design.md` gains the
  project folder's full contents and how the framework root, the project, and the work root are
  found. The registry, work, ticket, PRD, glossary, feature, and framework designs gain the
  properties, rules, and older shapes the skills already enforced.

### Fixed

- **The glossary matches how the plugin uses its terms.** *Feature* names the feature note, not an
  index note. *Framework root* is found by walking up or through the pointer file, not the folder a
  session starts in. *Orchestrator* and *Worklog* say the run is the only writer while it holds a
  ticket, since `/plan`, `/code`, and `/review` write too. *Roadmap* gains rows from `/plan` instead
  of only shrinking. *Run* covers the runs inside a roadmap run.

### Added

- **Twelve glossary entries** for terms the plugin uses without defining them: answerer, business
  plan, destination, diagram, end-to-end decision, feature note, the feature's tests, full
  verification, implementation plan, outcome, product area, and ready.

## [0.68.0] - 2026-10-20

### Fixed

- **`run-roadmap.sh` 2.2.0 reads the current registry.** It reads `repositories`, and still reads
  the older `repos`. It builds only the repositories whose `projects` name the run's project, or
  that name none. It finds the framework root by walking up from `--project`, so a project folder
  under `projects/` works, and it stops and asks for `--project` when the framework root holds
  several projects. From a repository, it follows `.sdlc.json` to the documents and grants the
  session access to them. It passes the project to `/run-roadmap`, which takes a new
  `--project <name>` argument.
- **`/run-roadmap` commits the code before it finishes the ticket.** A commit a hook rejects now
  stops the ticket as `blocked`, with the hook's reason in `blocked_by`. Before, the ticket was
  already `done` when the commit failed.
- **`/orchestrate-quick` follows `ticket-board`.** It claims the ticket as
  `orchestrate-quick-<n>` and writes `assigned` as `<role>-<n>`. An escalation or an abort stops
  the ticket as `blocked`, with `blocked_by`, and no longer leaves it `In Progress` with the
  assignee `user`.
- **A resumable `blocked` ticket is ready.** `/orchestrate`, `/orchestrate-quick`, and
  `/whats-next` now offer it, as `ticket-board` defines it.
- **One checkout holds one build.** `ticket-board`'s *Starting a ticket* now checks for another
  run's `in progress` or `review` ticket in the same work root, and drops the ticket when it finds
  one. A roadmap run in its own worktrees skips the check.
- **The `cto` agent's `defer` ends the run**, as `/run-roadmap` already did.
- **`/feature` uses the current feature note**: features at the framework root, `done` instead of
  `Shipped`, and no `shipped`, `area`, or `updated` written.
- **`/prd` uses the current PRD rules**: frontmatter in every destination, the framework root's
  glossary, and a repository-root `prd.md` read as an older shape.
- **`/plan` may write the PRD**, alongside `/prd`: it creates a missing one from its stub and folds
  in only the sections a request touches. The `prd` skill gains an *Altitude* section: the PRD
  names the product areas and why, in a few short paragraphs each, and anything a design doc would
  also have to say — flows, states, screens, edge cases, data — is deleted from it.
- **Ticket IDs follow what `build-roadmap.py` reads.** A code is two to eight characters, uppercase
  letters and digits, starting with a letter. A number is written with three digits and goes to
  four past `999`, and an existing one-to-four-digit number is read as it is. A board on a
  project-wide scheme such as `SW-001` keeps it. `ticket-board`, `feature`, and the ticket and
  feature designs say so.
- **The layout reference lists the PRD stub and the overview design stub** that `/setup` writes.
- **`create-note.py` 1.1.0** links the feature by a relative path outside a vault, and finds the
  framework root through `.sdlc.json` or `.sdlc/` when run from a repository.
- `/code`, `/review`, and `feature-interviewer` describe the pipelines as they now run.

## [0.67.0] - 2026-10-18

### Changed

- **A design doc names no work item.** The `design-doc` skill's rule against tickets now lists
  every form one takes — a ticket code, a link to a ticket or a worklog, an epic or its letter,
  a roadmap row, a release phase, a milestone, a follow-up, a deliverables section — and forbids
  attributing a fact to the work that produced it ("the limits SW-2191 set"). A PRD area code
  stays, because it links the PRD. Editing a doc that already names a work item removes it in the
  same edit.
- The skill's after-drafting check searches the whole doc for the ticket-code shape, for links
  into `work/`, and for the words *ticket*, *epic*, *phase*, *milestone*, *follow-up*, and
  *deliverable*.
- `sdlc-structure`'s link rule and `/plan` now name the ticket code and the epic among what a
  design doc never cites.

## [0.66.0] - 2026-10-15

### Added

- **Notes for a person.** When the code depends on an action no agent can take — a WAF rule in a
  cloud console, a secret, a DNS record, a third-party setting — the coding agent now reports it
  in a new `notes` array in its result block: `title`, `action`, `reason`, and `when`
  (`before-release`, `after-release`, or `anytime`). A note never stops the run; work the brief
  cannot finish without the action is still a blocker.
- **`scripts/create-note.py` writes every note**, so no model decides a note's path, name, or
  properties. It writes `features/<feature-name>/notes/<slug>.note.md` with `type: note`,
  `status: open`, the feature and ticket links, and the tags `sdlc/note` and `human-required`. A
  note whose file already exists is kept, so a fix turn or a resumed run that reports it again
  writes nothing twice.
- `/orchestrate`, `/orchestrate-quick`, and `/run-roadmap` run the script when the ticket
  finishes, name each note in the closing worklog entry, and list them in the report under
  *Needs a person*. A ticket that stops writes no note; its outcome entry names them instead.
  `/run-roadmap` commits the new note files with the ticket's documents. `/code` runs the script
  too, with the ticket or the feature the request names.
- The `feature` skill, the feature design, `sdlc-structure`'s layout and document kinds, and the
  glossary describe the `notes/` folder and the note.

## [0.65.0] - 2026-10-15

### Changed

- **A ticket no longer describes testing.** The ticket template drops its `## Testing` section,
  and `ticket-board` and its ticket guidelines move testing from what a ticket includes to what it
  leaves out. The test plan written during the run decides what is tested.

## [0.64.0] - 2026-10-15

### Fixed

- **`/plan`, `/whats-next`, `/setup`, and `build-roadmap.py` now use the board the rest of the
  plugin uses**, as `ticket-board` and `sdlc-structure` define it. Before this, `/plan` wrote new
  tickets into `tickets/todo/`, which every other command reads only as an older shape.
  - `/plan` writes each ticket into `work/backlog/` with `status: backlog`, `feature`, `priority`,
    `depends_on`, `createdAt`, and `updatedAt`. It writes no `Assignee`, `epic`, `type`, `id`, or
    `tags`, and `related` holds only the design docs the ticket builds. An epic goes into the
    roadmap of every project its feature names.
  - `/whats-next` reads the three `work/` buckets and the `assigned`, `claimed`, and `blocked_by`
    properties. A claimed ticket is never ready. A `blocked_by` line that is not a ticket ID is the
    escalation that waits on a person; `user` as an assignee no longer marks one.
  - `/setup` creates the framework root: `work/` with its three buckets, the glossary at the
    framework root, the project note, and the registry under `repositories`. Every stub carries
    its properties as frontmatter. It writes no `tickets/TEMPLATE.md`, and it offers to move an
    older `tickets/` board into `work/`, rewriting each ticket's properties on the way.
  - `scripts/build-roadmap.py` 2.0.0 finds the framework root the way every command does and
    reads `work/`. It knows the current statuses, and still reads `Not Started` and `Completed`.
    When a ticket's status and bucket disagree, the status wins. Each project's roadmap lists the
    tickets whose feature names that project, and with no `--project` the script rebuilds every
    project's roadmap. A new epic section gets its `**Feature**:` link and the feature's sentence.
    `--project` takes a name or a folder, and the new `--root` names the framework root.
- **The ticket template has a `Decisions` section.** `/plan`, the `implementation-planner`, and
  the `cto` already read the ticket's `Decisions`, but the template had no such section.

### Changed

- **`/plan` interviews with the `grilling` skill**, the one `/grill-me` runs, in place of one
  `AskUserQuestion` call. The interviewer's open decisions and assumptions seed the design tree;
  each round asks the whole frontier in prose, numbered, with a recommended answer; facts go to the
  interviewer through `SendMessage`, not to the user; and the interview ends when the frontier is
  empty and the user confirms. When `mattpocock-skills` is not installed, the command carries the
  same rounds and format itself.
- **The build pipeline of `/orchestrate` and `/run-roadmap` is redesigned**, as drawn in
  `diagrams/workflow.excalidraw.md` and specified in `workflow.design.md` sections 1–3:
  - **No interview.** The planner reads the feature folder itself: the ticket's `Decisions`, the
    feature note, the design docs, the solution designs, and the PRD. A fork the documents leave
    open comes back as `openQuestions`, which the answerer settles in one round. The interview
    stays in `/plan`, and `diagrams/plan.excalidraw.md` is a first draft of that workflow.
  - **The orchestrator runs every check itself.** No agent is used for the checks any more. Every
    new test must fail before the code exists ("Run each new test", with one sharpen round). After
    the code lands, the feature's tests run: every test file recorded in the worklogs of the
    feature's tickets. Full verification runs last. Only `/orchestrate-quick` still uses the
    `verify` agent.
  - **The code review is four `code-reviewer` agents at once**, one per focus: `correctness`,
    `conventions`, `security`, and `tests`. It runs after the feature's tests pass and before full
    verification. After a fix, the feature's tests run again and only the reviewers that blocked
    review again.
  - **New `test-strategy` skill**, holding the shared testing rules that both `test-planner` and
    `test-writer` now load.
  - **Agent contract changes:**
    - `implementation-planner` returns `verificationCommands` as `{ check, command }` entries, with
      `none` for a check the project lacks, and gains `openQuestions`.
    - `test-writer` reports each case's `command` and `observed` result.
    - `code-reviewer` takes an optional `Focus:` and reports `focus`.
    - The `cto`'s `decisions` request now answers the planner's open questions.
  - **New caps:**
    - one sharpen round for a new test that does not fail;
    - two feature-test fix cycles;
    - one code-review fix cycle;
    - one full-verification fix cycle.
- **A roadmap run works one feature at a time.** `/run-roadmap` selects a feature instead of a
  ticket. It claims the feature's dependency cluster: every unfinished ticket of the feature, and
  every unfinished ticket in another feature that those depend on. It then builds them in dependency
  order, one ticket per session, and selects the next feature only once the cluster is done.
  - The `cto` agent's `task-selection` request is now `feature-selection`, returning `featureCode`.
    It calls the end-to-end question once for the whole feature.
  - The result line gains a `feature` field. `scripts/run-roadmap.sh` 2.1.0 records it in
    `summary.tsv` as a new column after `outcome`, and prints it for each finished ticket.
  - `--max` still counts tickets, and every feature's commits still go on the one run branch.
  - The glossary's **Dependency cluster** and **Roadmap run** now describe the feature-based claim.
- **`/run-roadmap` runs as a roadmap run, `run-roadmap-<n>`, built in worktrees of its own.** The
  flow follows `diagrams/run-roadmap.excalidraw.md` and `workflow.design.md` section 6.1:
  - It **claims a ticket's dependency cluster** — the ticket and every unfinished ticket it depends
    on — reads every claim back, and builds the cluster dependencies first. A claim lost to another
    run sends it back to select; three in a row end the run.
  - It builds and commits in a **run worktree** at `<repository>-worktrees/run-roadmap-<n>`, on
    branch `run-roadmap-<n>`, in each work root the ticket and its direct dependencies name. The
    person's checkout is never touched, so a dirty checkout no longer blocks a run.
  - The **documents get their own commit** in the framework root, when it is a git tree.
  - **Any ticket that does not complete ends the run**, a `defer` included, and every end releases
    the run's claims and says how to resume.
- **`scripts/run-roadmap.sh` 2.0.0** names the run, passes `--run` and, on the last ticket,
  `--final` to every session, grants each repository's worktree folder with `--add-dir`, checks the
  run worktrees between tickets, and reports the run branch. New options `--max` (`--max-tasks` still
  works) and `--run N` to resume. `--keep-going` and `--allow-dirty` are gone; passing them warns.
  Exit 3 now covers every end that needs a person, including tickets left that none can select.
- **A ticket names its repositories**, as registry codes in a new `repositories` property,
  reversing the rule that a ticket never names its repository. `/plan` writes it when the answer is
  clear. When a run picks a ticket whose field is empty or names a code the registry lacks, the new
  **`repo-resolver`** agent works it out and the run writes it onto the ticket, so no later run
  resolves it again. An answer the evidence leaves open goes to the person in `/orchestrate` and
  `/orchestrate-quick`, and ends a `/run-roadmap` run for a person. The `cto` no longer answers a
  `work-root` question.
- **Glossary**: new **Dependency cluster**, **Roadmap run**, and **Run worktree**; **Claim** covers a
  cluster claim.

### Fixed

- **The diagram builder sizes each shape to fit its label** — a diamond needs about twice its
  label's width — so Excalidraw no longer wraps a label and grows the shape over its neighbours.
- **`excalidraw_md.py validate`** no longer rejects a drawing in which two labels share a line,
  such as two `yes` arrows.

### Added

- **Tests come before the code, and from someone other than the coder.** `/orchestrate`,
  `/orchestrate-quick`, and `/run-roadmap` gain four stages between the plan review and the full
  verification:
  - **Test plan** — the new **`test-planner`** agent drafts the cases from the ticket, the design
    docs, and the decisions before it sees the plan, then attaches them to the interfaces the
    approved plan exposes. Each case names the bug it catches and takes the cheapest type that
    catches it, and the plan lists what goes untested and why. Coverage is never a reason, and a
    plan with no case skips the test stages.
  - **Write tests** — the new **`test-writer`** agent writes exactly the planned tests and proves
    each fails because the behavior is missing. The orchestrator fingerprints every file it wrote.
  - **Implement** — `coding` builds until the written tests pass and never changes a test. A
    changed test file goes back to be restored. A test it believes is wrong becomes a **test
    dispute**, and `test-planner` rules on it: `upheld`, `revised`, or `escalate`.
  - **Targeted verify** — a fresh `verify` runs only the written tests and the existing tests of
    the changed files. It passes to the full verification and code review, or goes back to
    `coding`.
  - New caps: two targeted fix cycles, and one dispute round per ticket.
- **`verify`** has a targeted scope. **`implementation-planner`** plans no test cases and names
  each work item's interface instead. **`code-reviewer`** judges the tests against the test plan.
  **`cto`** rules on the new caps. The workflow design, the glossary (**Test plan**, **Test
  dispute**), `agent-pipeline`, and the Codex role table describe the new stages.

### Changed

- **The skills follow the SDLC framework design in `designs/`.** The structure is no longer one
  project folder. It is a **framework root** that holds the registry, the glossary, every feature,
  and every ticket, with the projects under `projects/`.
  - **`sdlc-structure`** describes the framework root and its tree. It resolves the framework root
    by `sdlc.json` and then the project. It adds the project note (`type: project`, with a
    `backlog`, `in progress`, or `done` status). The registry is now `repositories`, where each
    entry has a `path`, an optional `projects` list, and an optional `what` line. A work root
    that lists `projects` is changed only while working on one of those projects. Properties are
    frontmatter in every destination, and only the link form changes outside a vault. An
    older-shape table maps every older value onto the current one.
  - **`ticket-board`** describes `work/` and its `backlog/`, `in-progress/`, and `done/` buckets,
    and the bucket follows the status.
    - The statuses are `backlog`, `in progress`, `blocked`, `review`, and `done`, with the
      transitions the ticket design allows.
    - A ticket carries `feature`, `assigned` (`coding-2`), `claimed` (`orchestrate-2`),
      `blocked_by`, `createdAt`, `updatedAt`, and the usage properties `timing`, `tokens`, and
      `cost`.
    - The claim rules decide which ticket is ready. Every stop leaves the ticket `blocked` with a
      reason, and only the orchestrator writes the board.
    - The roadmap sits in each project's folder. The ticket template no longer lives in `work/`.
  - **`feature`** puts features at the framework root. A feature note carries `name`, `code`,
    `projects`, `status` (`backlog`, `in progress`, `done`), `goals`, and `personas`. `area`,
    `customer_facing`, `shipped`, `non_goals`, and the Open work section are gone.
  - **`glossary`** describes the one glossary at the framework root, with `type: glossary`
    frontmatter, the heading rules, and the escaped pipe inside a table.
  - **`prd`** describes `prd.md` beside the project note, with `type: prd`. The PRD is optional,
    and a project holds at most one.
  - **`design-doc`**, **`diagrams`**, **`product-intent`**, **`business-plan`**,
    **`ai-planning-workflow`**, **`agent-pipeline`**, and **`frontend-design`** now use the new
    paths and status words. The Codex entry points describe the same things.

- **`product-docs` is now `sdlc-structure`, and it holds the whole structure the plugin creates.**
  The skill used to say where the documents live. It now also says what the docs root holds:
  - **The layout reference** has the folder tree, the folder rules, what `/setup` creates and leaves
    empty, which command writes each part, how the structure grows and shrinks, and the older shapes
    a project may still be on.
  - **The document-kinds reference** gives every kind of document with its path, its `type`, its
    states, the skill that governs it, the command that writes it, and what it cites.

  The skill file itself is now a short index that sends a command to the one reference its job
  needs. Four references hold the rules the skill already had: ownership and links, the docs root
  and the registry, the work root, and the destinations with the vault shape. `/setup` points at the
  layout reference instead of keeping its own copy of the tree. Every agent, command, Codex entry
  point, document skill, and the README now names `sdlc-structure`.

## [0.63.0] - 2026-10-07

### Added

- **`clean-writing` becomes two skills: `technical-writing` and `social-writing`.** One rule set was
  answering two different questions — how a document reads, and how a post written for a feed reads
  — and they disagree at the first line. A document opens with context and gives the answer before
  the reasoning. A post opens with a hook and withholds the payoff. A single standard could not
  hold both without being wrong about one.

  - **`technical-writing`** is for a text the reader works from: a document, a spec, a PRD, a
    design doc, a ticket, a report, a review verdict, a commit message, a pull-request body, a
    runbook, release notes. Context, then the answer, then the evidence, then the ask.
  - **`social-writing`** is for a text written for a feed: a LinkedIn post, a tweet, a thread, a
    caption, an announcement. Hook, body, close — and the reader gives the first line about one
    second. Re-pitch mode moved here, which is where a message that did not land belongs.
  - **Both follow one template**: purpose and reader, output structure, rules grouped by
    metadiscourse category (stance and voice, reader engagement, hedging and boosting,
    signposting) each with the reason it exists, the failure modes to avoid, worked weak-and-strong
    examples, and a final check to run against the draft.
  - **`clean-writing` is gone**, and all 34 files that named it now name `technical-writing` —
    every agent, command, Codex mirror, document skill, and the README. None of them writes for a
    feed, so none of them loads `social-writing`.

- **One code scheme across both skills.** A code's first letter names its skill (`T` or `S`) and
  its second names its group (`S` structure, `V` stance and voice, `E` reader engagement, `H`
  hedging and boosting, `G` signposting, `A` avoid), so `TA2` is the technical sentence-length rule
  and `SH4` is the social rule against hedging the hook. No code means two things, every rule in
  both skills has exactly one, and each registry carries the default severity plus whether a script
  or a reader decides the finding. The numbered `Rule 1`–`Rule 6` scheme and the `CW`/`TW`/`SW`
  prefixes are retired; the one place that cited a rule number, the figure-of-speech exception in
  `/explain`, now cites `TA6`.

- **`/review-text` names the register before it reads.** It picks technical or social from the text
  itself rather than from what the user called it, loads that skill, runs that skill's final check,
  and never carries a finding from one register into the other. It reports which register it
  applied — in the first line for the person, and in a `registers` field for a tool — and asks
  rather than guessing when the register is genuinely unclear.

- **`clean-writing` fires on review as well as on writing.** The skill described one trigger —
  before you write — so a user who pasted a text and asked whether it reads well got an opinion
  instead of the standard. Both descriptions now name two triggers: before you write any text a
  person reads, and whenever the user asks you to review, edit, proofread, tighten, or improve a
  text written for people. The skill is framed as the rules for any text written for people, and
  it governs a text the user hands you the same way it governs one you write yourself.

- **`/review-text` — review a text written for people, and return findings a tool can read.**
  The command takes a path, a folder, a pasted text, or nothing and reviews the last text in the
  conversation. It reports for the person first: the verdict, then each finding with the text as it
  stands and the sentence that replaces it, ordered by what the reader loses. It then ends with one
  fenced `json` block holding the target, the verdict, the counts, and a finding per entry — rule
  code, severity, line, the exact span, the problem, and the fix. The span is the anchor and the
  line is a hint, so a tool locates a finding by searching for the span and a line nobody can count
  is `null` rather than a guess. `fix` as the last word applies every finding that carries a
  replacement and leaves the rest to the author. A Codex mirror reads the same command.

- **A rule-code registry, so one finding means one thing.** `clean-writing` gained
  `references/rule-codes.md`: a stable code for every checkable rule, numbered to match the rule it
  comes from — `CW4` is Rule 4, `CW2.9` is the ninth item under Rule 2. Each code carries what it
  checks, the severity a review starts from, and whether a script can decide it, a reader must, or
  a script finds the candidates and a reader confirms them. Codes never change meaning and a
  dropped code is retired rather than reused, which is what lets a report, a `json` block, and a
  future linter agree. The registry also names what no code covers: code, identifiers, paths,
  commands, quoted output, and the agents' contract blocks.

- **Review mode — how a review of a text reports what it finds.** The six rules are the criteria
  and the pre-send checklist is the instrument, worked one line at a time. The verdict comes
  first, every finding names the rule it breaks and carries the sentence that replaces it,
  findings are ordered by what they cost the reader, and the author's claims are left alone — a
  sentence you cannot parse is a question, not a guess. A sound text gets no invented findings,
  and a review returns findings rather than a rewritten text unless the user asked for the
  rewrite.

### Changed

- **`clean-writing` splits its rules into three registers.** One rule set was answering two
  different questions: how a document reads, and how a message to a person reads. They are not the
  same job, and rules written for one were being applied to the other.

  - **`references/base-rules.md`** keeps what every text obeys, whoever reads it: Rule 1 (context
    first), Rule 2 (plain, unambiguous English), Rule 4 (name the thing, not the file), Rule 5
    (the answer before the reasoning), and Rule 6 (cut what the reader does not need), plus the
    checklist that closes every output.
  - **`references/technical-writing-rules.md`** is for a text the reader works from. It takes
    Rule 3 (the project's ubiquitous language, and the `glossary` skill with it) and adds nine:
    purpose before mechanism, a term of art defined at its first use, procedures as numbered
    steps with preconditions first, the edges specified rather than only the happy path, nothing
    stated that was not verified, one home per fact with a link instead of a restatement, the
    shape the reader's job needs, exact versions, flags, and defaults, and no sales language.
  - **`references/social-writing-rules.md`** is for a text addressed to a person. Nine rules: the
    ask in the first two lines, one ask per message, "I" and "you" with the actor named, bad news
    early and plainly with the next step before the explanation, no inflation, a position given
    with its confidence, the right audience with nobody's private context widened, a reply the
    reader can give in one line, and a last line that names who owns the next step.

  **Rule 3 kept its number** when it moved, so every reference to a numbered rule in this plugin
  still lands, and the base file says where it went rather than leaving a gap. A text can be both
  registers — a pull-request body for a named reviewer is — and then both apply, with the stricter
  rule winning.

- **The rule-code registry covers all three sets, under three prefixes.** `CW` for a base rule,
  `TW` for a technical one, `SW` for a social one, each with what it checks, the severity a review
  starts from, and whether a script decides it or a reader must. A rule that moves between files
  keeps its code, which is now written into the registry's own rules.

- **`/review-text` names the register before it reads.** It picks technical, social, or both from
  the text itself rather than from what the user called it, reads that register's rules, runs the
  base checklist and then the register's, and reports which registers it applied — in the first
  line for the person, and in a `registers` field for a tool.

- **`clean-writing` drops the ASD-STE100 reference.** Rule 2 borrowed a standard's name, and the
  name did no work: the file could not check the standard's 900-word dictionary, so it ended by
  telling the reader never to claim compliance with the thing it had just cited. The rule is now
  *Write plain, unambiguous English*. All twelve of its items are unchanged, and so are their
  codes — only the standard's name and the paragraph that guarded it are gone. The skill
  description, the rule-code registry, and the README summary say plain unambiguous English too.

- **`clean-writing` splits into an entry point and a reference.** The skill file was the whole
  standard, so every caller that loaded it paid for all six rules in full before it wrote a
  sentence. The rules now live in `references/base-rules.md`, and the skill file keeps what a
  reader needs to decide and to route: what the standard governs, what it leaves exact, the six
  rules as one line each, and re-pitch mode. The reference is required reading before the first
  sentence written for a person — the one-line list is an index, not a substitute.

  - **No rule changed, and no rule moved number.** Rules 1 through 6 read exactly as they did,
    and so do their examples and the pre-send checklist, which travels with the rules. Every
    reference to a numbered rule elsewhere in the plugin still points where it did.
  - **The Codex mirror needs no edit.** It already tells the runtime to read every reference the
    skill file requires, and to resolve each path against the skill's own folder.

## [0.62.0] - 2026-10-01

### Changed

- **`clean-writing` is loaded only where a person reads a document.** The skill is for prose a
  reader works from — a PRD, a design doc, a plan, a review verdict, a report, a ticket. The coding
  and verification path returns a result, not a document, so three places stopped loading it: the
  `coding` agent's summary, the `verify` agent's report, and the `/code` command's report. The rules
  that mattered in those three stayed, written out where they apply.

  - **The `coding` agent** keeps the outcome before the mechanics, a blocker named in plain words,
    and one short active sentence per work item. Code, paths, identifiers, command output, and the
    `json` block stay exact, as they did.
  - **The `verify` agent** keeps the verdict first, the failing test or missing dependency named
    exactly, and the rule that a skip is never reported as a pass. An all-pass run needs no prose at
    all, which the agent already said.
  - **`/code` loads one skill before it spawns**, `agent-pipeline`, where it loaded two. The Codex
    mirror of the command says the same.

  Every other caller is unchanged. The three orchestrators still write their reports and ticket
  worklogs under the skill, and so do the document commands and the planning, interview, review, and
  cto agents.

## [0.61.0] - 2026-09-30

### Added

- **`clean-writing` Rule 6 — cut what the reader does not need.** A sentence earns its place by
  changing what the reader knows, decides, or does. Five things go: a detail that is true only
  sometimes, the reader named and the reason for writing, a point said a second way, the fourth
  example onward, and background nobody acts on. The rule is appended rather than inserted, so every
  reference to Rules 1 through 5 elsewhere in the plugin still points where it did.

  - **The first of the five is an accuracy rule, not a length rule.** "Reviews the code that was
    just written" is wrong when the review target is a branch from last month. The rule asks for
    what holds in every case, which is usually shorter as well as true.
  - **The checklist gained two lines.** Every sentence changes what the reader knows or does, and no
    claim is true in only some cases.

### Changed

- **`clean-writing` follows Rule 6 itself.** Out went the opening paragraph about what the writer
  did over many turns, the aerospace provenance of ASD-STE100, the closing sentence that repeated
  the plain-word rule above it, three of the 12 document kinds the governing section listed, and the
  glossary rule's enumeration of what the `glossary` skill already holds. One sentence survives from
  the opening: the reader was never in your context window. Four of the skill's own breaches went
  with the padding — three semicolons and one dash joining two ideas.
- **The code-reviewer agent reads whatever the review target is.** Its description and its first
  instruction said "the code that was just written", which contradicted the input section three
  lines below it: the target may be a branch, a commit range, or a list of files, and that code can
  be months old. Both now say "the code under review", and the README's line for the agent says the
  same.
- **The agent's plugin skill checklist is a vertical list.** Each of the four skills it judges code
  against had its flags packed into one sentence of 40 words or more. Every flag is now its own
  line, which is what Rule 11 asks for when the reader acts on each part separately. The rest of the
  agent's prose was rewritten under the skill: six sentences split at a semicolon or a dash, "green
  tests" and three metaphors replaced, and the PRD named in words instead of by its file name.

## [0.60.0] - 2026-09-30

### Added

- **A ticket records what it depends on, so the roadmap can be generated.** `Depends on` is now a
  ticket field — the `depends_on` property in a vault, a list of bare IDs — and it holds the
  dependency graph. It is **never pruned**: an entry stays after the work it names is finished,
  because what a task depended on is a fact about the task and not a status. The roadmap's cell is
  the outstanding subset of that list, computed rather than typed.

  - **IDs, not wikilinks**, in the one place a vault reference is not a link. The ID is what the
    board cites everywhere else, a slug can be corrected without editing every ticket that waits on
    the one renamed, and a query matches an ID exactly. The clickable link is already in `related:`.
  - **A dependency on an ID no ticket carries is not satisfied.** It reads as unfinished and the
    task stays blocked, rather than quietly starting work whose prerequisite may never have been
    built.

- **`scripts/build-roadmap.py` rebuilds every table from the tickets.** One row per open ticket,
  its priority and status from the ticket, its blockers computed, and the rows in the order the
  `ticket-board` skill defines. `--check` writes nothing, prints what differs as a diff, and exits 1
  when the tables do not match — so it also answers "has this file drifted?" for a read-only
  command. Python 3, no dependencies, and it works in a vault or a repository.

  - **It never writes a ticket, invents a task, closes an epic's section, or decides a feature has
    shipped.** Those need a person. It reports them instead — a missing priority, a dependency on an
    unknown ID, a circular dependency, an epic with no section, an epic whose work is all finished.
  - **A rebuild cannot delete a dependency graph.** On a board written before the ticket carried the
    field, a row names blockers its ticket does not, and the roadmap is then the only copy. Those
    IDs are kept in the row and reported for copying into the ticket, never dropped. `/setup` offers
    that migration before the first rebuild.
  - **`/run-roadmap` rebuilds before it collects candidates**, because nobody is there to notice a
    stale row. `/whats-next` runs `--check` and reports. `/setup` offers the rebuild.

### Changed

- **A blocker now carries the highest priority of anything waiting on it.** The sort rule said an
  urgent task blocked by a slower one sits below it, which was true but incomplete: the `Low` chore
  holding up `Critical` work sank below unrelated `Medium` work, so the pipeline picked the
  `Medium` and the urgent task waited behind all of it. Now that chore rises to the urgency of what
  it blocks. A `Low` row at the top of a table is not a mistake — the row under it is the urgent
  task it is holding up.
- **The `Depends on` cell is no longer edited on its own.** Change the ticket's list when the
  dependency changes, and let the cell follow. This supersedes 0.59.0's statement that the
  dependency graph lives in the roadmap and nowhere else — it lives in the tickets now, which is
  what made generating the tables possible.

## [0.59.0] - 2026-09-29

### Changed

- **The roadmap reflects the tickets, and drift is corrected where it is found.** A row is a view
  of a ticket, never a second opinion about it. The ticket is the record for both `Status` and
  `Priority`; when the two disagree the ticket wins, and the row is corrected — never the other
  way round.

  - **A stale row is fixed the moment its ticket is read.** `/orchestrate`,
    `/orchestrate-quick`, and `/run-roadmap` open every candidate's ticket already, so they now
    correct a `Priority` or `Status` cell that does not match it, re-sort the epic's table when
    the priority moved the row, and pick the task from the corrected order. They fix only the rows
    whose tickets they read: a row nobody verified is not a row anybody may rewrite, which is what
    keeps two branches editing different lines.
  - **`/whats-next` reports the mismatch instead of fixing it**, because it writes nothing. It
    names the disagreement in one line and uses the ticket's value when it says what to start
    first.
  - **`/setup` rebuilds the whole file from the tickets**, and is the only command that does. It
    offers the rebuild when a table has no `Priority` column, when a row disagrees with its
    ticket, when an open ticket has no row, or when a row's ticket is already finished. The one
    thing a rebuild never regenerates is a `Depends on` cell: the dependency graph lives in the
    roadmap and nowhere else, so those cells are carried across unchanged.

## [0.58.0] - 2026-09-29

### Added

- **A roadmap table now carries `Priority`, and is kept sorted by it.** Every row got a `Priority`
  cell that mirrors its ticket's own `**Priority**` field, alongside `Status`. Within one epic's
  table, rows sort `Critical` first, then `High`, `Medium`, `Low` — with one hard rule overriding
  priority: a row never sorts above a task still named in its own `Depends on` cell. Reading a
  table top to bottom is now reading the order to build in, not the order tasks were added.
  `ticket-board` re-sorts a table whenever a priority changes, a dependency clears, or a task is
  added — the file is not an append log.

  - **`/plan` sets a task's priority**, defaulting to `Medium` unless the request or the interview
    names urgency, and shows it in the breakdown table so the user can adjust it before approving.
    It inserts an approved row at its sorted position instead of appending it, and writes the same
    value into the row and the new ticket.
  - **The task-picking commands say what "first in roadmap order" now means.** `/orchestrate`,
    `/orchestrate-quick`, `/run-roadmap`, `/whats-next`, and the `cto` agent already picked the
    first ready candidate in roadmap order; that is now explicitly the highest-priority ready
    task, because the table is kept sorted. `/whats-next` and the candidate lists now show each
    task's priority.
  - **A row or ticket from before this rule may carry no priority at all.** Treated as `Medium`
    until corrected, with the assumption said in the report — the one case where the sort order is
    a guess rather than a decision someone made.

## [0.57.0] - 2026-09-29

### Changed

- **Related documents are always a `related:` frontmatter property.** No document holds a
  `**Related**:` line, a `## Related` section, or a list of related specifications in its body. The
  rule applies in every destination. In a `repo` or `folder` destination, `related:` is the one
  frontmatter property, and every other field stays a `**Field**: value` line. Each entry is one
  link with no reason beside it: a quoted wikilink in a vault, and a relative path in a repo or a
  folder. A ticket is named by its file name alone, because it moves between status folders. The
  rule lives in the `product-docs` skill.

  - **Ticket template**: the `## Related` section is gone, together with its unused `PRs` and
    `Worklog` lines. The feature stays in its own field. `related:` holds the PRD area, the design
    docs, the goal, and the sibling tickets.
  - **Design docs**: the `**Related**` header line is now the `related:` property, in the
    `design-doc` skill and in the overview design doc that `/setup` writes.
  - **Business plan**: the `**Related**` line under the title is now the `related:` property. It
    links the PRD, the roadmap, and the design docs the plan cites. Section 2 already lists the
    features, and section 5 lists the competitors.
  - **PRD**: the optional **Related specifications** block is gone. The PRD lists its design docs
    in `related:`, and never lists the business plan.

## [0.56.1] - 2026-09-29

### Removed

- **The roadmap and glossary templates no longer open with a paragraph about the plugin's own
  rules.** `/setup` wrote a roadmap that explained task deletion, the status values, epic codes and
  the ticket folders, and a glossary that explained its own ordering and linking. Those rules live
  in the `ticket-board` and `glossary` skills; the documents now start with their content.

## [0.56.0] - 2026-09-29

### Changed

- **A non-goal is now only ever a thing the product has not planned.** `Adopted` is gone as a
  non-goal status, and so is the `became` property. A non-goal is `Excluded` or `Deferred`, and
  both mean the same kind of thing: something a customer might ask for, or something a competitor
  provides, that this product does not do and is not building.

  - **The product commits to it, the note goes.** The new "Adopt a non-goal" procedure in the
    `product-intent` skill writes the goal, carries the non-goal's reason into it, repoints every
    citation (a feature's `non_goals`, a competitor's `provides`, a business-plan gap), deletes the
    note, and moves its PRD line from the non-goals list to the goals list. Version control keeps
    the superseded decision, which is where one belongs.
  - **A kept note contradicted its own type.** An adopted non-goal read as a refusal and meant a
    commitment, so a reader had to check a status to tell which, and every query over the folder
    had to filter it out. One that forgot reported a committed goal as "not planned" — which is
    what happened in a real vault, in seventeen competitor notes at once, because only the PRD's
    query carried the filter.
  - **The non-goals list in the PRD is now every note in the folder**, with no status filter to
    remember.

## [0.55.0] - 2026-09-28

### Added

- **The PRD is now assembled from notes instead of holding everything itself.** Five pieces of the
  product definition became their own notes under `<docs root>/product/`, governed by the new
  `product-intent` skill: a **goal**, a **non-goal**, a **persona**, a **problem**, and a **success
  metric**.

  - **Two tests decide what earns a note**: something outside the PRD points at it, and it has a
    state of its own. That is why these five and no others. An open question is deleted the week it
    is answered, so it stays a bullet. A product area is a paragraph that only means something
    beside the paragraphs around it, so it stays prose.
  - **Each note has a lifecycle the old prose could not carry.** A goal is `Committed`, `Met`, or
    `Dropped`. A non-goal is `Excluded`, `Deferred` with a revisit date, or `Adopted` with a link to
    the goal it became. A metric carries its last measured value and the date it was read, so a
    stale number is visible as stale.
  - **A feature now cites what it is for.** Its index gained `goals`, `personas`, and `non_goals`.
    Opening a feature that fits no goal is a stop-and-say-so, not a shrug: either the product gained
    a goal nobody wrote down, or the feature is not worth building.
  - **Questions no single document could answer are now queries.** Which features advance one goal;
    which goal has nothing being built for it; which deferred non-goal is due for review; which
    metric has gone stale.
  - **`/setup` offers the split**, like every other migration: it proposes the mapping from the
    PRD's sections 2, 3, 4, and 7, writes the notes with the words the PRD already used, rewrites
    those four sections as one line per note, and links the features and the business plan. A
    project that declines keeps a whole PRD, which every command still reads.

### Changed

- **The PRD keeps the prose and composes the rest.** Sections 1, 5, and 6 — the overview, the
  product areas, and the cross-cutting qualities — stay the PRD's own narrative. Sections 2, 3, 4,
  and 7 became one line per note: the link, then the statement in a few words, so a reader follows
  the list without opening a file.
- **The business plan links the notes it sells.** A segment in section 3 is a persona note plus a
  price, and a milestone in section 12 links the metric note that already holds the definition and
  the measured value.
- **A problem note never says what the product does about it.** The goal that answers it says that,
  once. That split is what stopped the problem statement from existing in two documents.

## [0.54.0] - 2026-09-28

### Added

- **The feature is now an entity in the framework, with `/feature` and the `feature` skill.** A
  feature is one thing a customer can do. It owns a folder in `features/`, an index note named
  `<feature>.feature.md`, and every design doc that belongs to it. Everything that needs to point
  at a feature points at that one note.

  - **The feature and its epic are one thing.** `ticket-board` already defined an epic as the group
    of tasks that deliver one feature, so the two now share one uppercase code. The feature note
    carries it, the roadmap epic section links the note with a `**Feature**:` line, and every
    ticket under the epic takes the code as its prefix.
  - **The roadmap shrinks; the feature register does not.** An epic's section is deleted when its
    last task is done, and its feature note stays, marked `Shipped`. `features/` is what the
    product does, `roadmap.md` is what is left, and `tickets/done/` is what happened.
  - **A status is verified against the code.** A feature is `Shipped` only when the work root holds
    the whole of it. The board can lag the code and the code can lag the board, so every command
    that writes or quotes a status reads the repository first and corrects the note when the two
    disagree.
  - **The business plan's list of what the product does is generated.** Section 2 is a Dataview
    query over `features/` in a vault, and a written table everywhere else. A capability with no
    feature note is not typed into the plan — the feature is opened instead. `customer_facing:
    false` keeps a platform epic out of the table.
  - `product-docs` now names the `features/` folder and the `feature` type, and the ticket template
    carries a `**Feature**` field.

### Changed

- **Each fact now has one owner, and `product-docs` names it.** Five documents describe the same
  product, so a new table says which one holds each fact and what everyone else does instead. The
  chain runs plan → PRD → feature → design → ticket: each step adds detail and repeats nothing, and
  a link only ever points up it.

  - **The PRD owns the problem, the personas, the product areas, and the cross-cutting
    guarantees** — and now explicitly carries no money: no price, no margin, no market size, and no
    claim that the product beats a named competitor.
  - **The feature index owns what one customer can do, and whether it ships.** Its body is a
    pointer with a name on it: two tests now catch a sentence that belongs to the PRD area or to a
    design doc.
  - **The business plan owns money and links the rest.** Its problem paragraph became a link to the
    PRD, its customer table keeps only the commercial half of a persona, and the "what makes it
    different" points that used to sit in section 2 moved into the competition section, where the
    competitors they are a claim about already live. A new check asks whether any sentence would
    survive with every number deleted.
  - **A design doc starts where the others stop**: at how the thing works.
- **A design doc's folder is decided by ownership.** A doc that belongs to one feature sits in that
  feature's folder, `features/<feature>/<subject>.design.md`. A doc that underpins every feature —
  an app shell, an authentication model, a shared data model — stays in `designs/`. `/design` asks
  one question to settle it: would this doc still be needed if the feature were dropped?
- **A PRD area is not a feature.** The PRD keeps describing a handful of product areas in prose,
  and the features that sit inside an area each get their own note, carrying the area's anchor code
  in an `area` property. The PRD never becomes a list of features.
- **`/setup` migrates a project that has no `features/` folder.** It proposes one feature per
  roadmap epic, shows which design docs move into each feature folder and which stay cross-cutting,
  and moves them after you approve the table. Like every other migration in `/setup`, it needs an
  explicit yes, and a project that declines keeps working — every agent reads the older shape as a
  fallback.
- Every agent that reads the product documents now reads the feature note for the task it is
  working on: `feature-interviewer`, `implementation-planner`, `plan-reviewer`, `code-reviewer`,
  and `cto`.

## [0.53.0] - 2026-09-28

### Added

- **A business plan is now a document the plugin writes and keeps, with `/business-plan` and the
  `business-plan` skill.** The PRD says what the product does. The business plan says who pays for
  it, what one customer earns and costs, and how many customers the business needs. It lives in
  `business/` in the docs root, beside a `competitors/` folder that holds one note per competitor.

  - **Every figure is a fact or an assumption.** A fact links its source. An assumption gets a
    numbered row in a register, so a reader can see which numbers are guesses and replace each one
    when a measured value exists.
  - **Each topic is written once.** The summary points at sections instead of restating them, and
    every other mention is a link to the section that owns the topic.
  - **Competitors are researched, never remembered.** Each note takes its prices from the
    competitor's own pages, and it records the sources and the date they were read. A note older
    than 90 days is refreshed before the plan quotes it.
  - **In a vault, the plan lists the competitors with a Dataview query.** A new or refreshed
    competitor note shows up in the plan without an edit to the plan. Outside a vault, the plan
    keeps a Markdown table instead.
  - `product-docs` now names the `business/` folder and the `business-plan` and `competitor` types.

## [0.52.0] - 2026-09-28

### Changed

- **Prose a person reads no longer carries a file name, an identifier, or a section sign.** A new
  rule in `clean-writing` — *Name the thing, not the file it lives in* — bans `§` and `¶`, file
  names, folders, extensions, identifiers, and code snippets from inside a sentence. The reader
  knows the product; they do not know your tree, and on a phone they cannot open it. So a report
  says "the nightly export dropped rows", not "the race in `ExportQueue.flush()`", and "see the
  ticket for user login", not the ticket's file name.

  The exact strings did not disappear — they moved beside the prose, where a reader who must act on
  one still gets it verbatim: a command in its own fenced block, the files a change touched in a
  list, a defect's location in the issue list next to the issue. A document's citation of another
  document is unchanged, because a wikilink is a link and not a sentence. The rule about being
  specific now asks for numbers and names in the prose and keeps the paths in the list under it.

## [0.51.0] - 2026-09-28

### Added

- **One board can now drive several code repositories, and running from the vault is the
  recommended shape.** Until now the workflow ran one way: a session inside a code repository found
  its documents through `.sdlc.json`. A product built from a web app and an API needed two boards,
  or one board only half of the work could reach. Now the pointer runs both ways — start a session
  in the vault, pick a task from one roadmap, and it is built in whichever repository it belongs to.

  - **`sdlc.json` in the docs root is the registry.** One entry per repository: a short code, the
    path, and one line saying what belongs in that repository. It is machine-local, and `/setup`
    gitignores it when the docs root sits in a git tree.
  - **`/setup` writes both pointers** — the registry in the docs root, and `.sdlc.json` in every
    repository it names — and it now runs from either end. Started in the vault, it asks which
    repositories the product is built in; started in a repository, it registers that one.
  - **A ticket still names no repository.** The run resolves the **work root** when it picks the
    task, from the design doc the ticket cites, the ticket, the epic, each registry entry's `what`
    line, and the code already in each candidate tree. It asks you when the evidence leaves it
    open, and the `cto` agent answers instead in an unattended run — a new `work-root` request.
    The choice and its evidence are written into the worklog, which is the only record of where a
    task was built.
  - **Every stage now runs against the work root**: `git -C <work root> …`, `cd <work root> && …`,
    that repository's `AGENTS.md` and `CLAUDE.md`, its verification commands, its code review, and
    its commit. The planner carries `workRoot` in the context pack, so the reviewer, the coding
    agent, and the verifier all land in the same tree.
  - **`run-roadmap.sh` runs from the docs root.** It reads the registry, grants the session each
    repository with `--add-dir`, checks every tree is clean before it starts and between tasks,
    commits each task in the repository it landed in, and reports a commit range per repository.
    `--docs-root PATH` runs it from anywhere. The `RUN-ROADMAP-RESULT` line gained a `workRoots`
    field.
  - **A task that must change two repositories at once** implements, verifies, reviews, and commits
    in each, and passes only when both pass.

### Changed

- **Nothing changes for a single-repository project.** A session started inside a repository
  behaves exactly as before: the registry is read only when the session starts in the vault, and a
  docs root with no `sdlc.json` still drives the one repository whose `.sdlc.json` points at it.

## [0.50.0] - 2026-09-28

### Changed

- **`/scaffold` is now `/setup`.** The command creates a home for the product documents and
  migrates what a project already keeps — it does not scaffold code — so the name said the wrong
  thing. `$sdlc:scaffold` is now `$sdlc:setup` in Codex, and every command, skill, and agent that
  named the old entry point names the new one. **Breaking**: `/scaffold` and `$scaffold` no longer
  resolve.

- **An Obsidian vault outside the repository is the recommended docs root.** The question `/setup`
  asks is unchanged, but the vault is the recommended answer now, and the repository is the
  alternative. The documents then stay readable and editable without the repository on every device
  the vault syncs to, they stay out of the code's history — no branch switch rewriting the roadmap,
  no two branches conflicting over one ticket, no documents in a pull request — Obsidian reads the
  board as a queryable database of properties and backlinks, and one vault holds every project.
  The repository (`.sdlc/`) is still the right answer for a team that reads these documents only
  through the repository, and it is still the shape every command falls back to when no
  `.sdlc.json` points elsewhere. Nothing about how a vault is written changed.

## [0.49.1] - 2026-09-28

### Changed

- **`/scaffold` can put the documents in the vault root.** A vault kept for one product needed a
  folder inside it, which made a docs root named after the vault it already sat in
  (`sdlc-obsidian/sdlc-obsidian/`). Now the command looks at what the vault root holds, ignoring
  `.obsidian/`: an empty vault, or one holding only this plugin's own documents, **is** the docs
  root, with no folder and no question. A vault holding notes of its own still gets the offer of a
  product-named folder, because `prd.md` should not land among them — but the user can pick the
  vault root.

## [0.49.0] - 2026-09-28

### Added

- **`/run-roadmap` builds the roadmap with nobody in the room.** It is `/orchestrate` with the human
  taken out: the same stages, the same gates, the same caps, and **no `AskUserQuestion` at any
  stage**. One invocation is one task, from pending to committed.

- **The `cto` agent is what sits where you would.** It reads the PRD, the glossary, and the design
  docs on its first turn, and it is spawned once and resumed for every question in the run, so one
  line of judgment covers the whole roadmap. It answers three requests:

  | Request | What it decides |
  | --- | --- |
  | `task-selection` | Which candidate task to build, and whether the task gets end-to-end tests |
  | `decisions` | Every open decision the feature interview raised, every assumption, and the out-of-scope list |
  | `escalation` | What happens when a stage runs out of retries — `retry` with guidance, `rescope`, `defer`, or `stop-run` |

  It decides in a fixed order — the PRD and the design docs first, then the acceptance criteria, then
  precedent, then the reversible option — and it names the cost of every decision it makes. It writes
  no file: the command records each answer in the ticket and the worklog.

- **The hand-back bar is the edge of its authority.** The CTO stops the run and leaves the ticket for
  a person only for money, credentials it does not hold, anything irreversible, the security or
  permission model, a legal or licensing call, a PRD contradiction it cannot settle from the
  documents, and work the roadmap does not authorize. Everything else — a library choice, a data
  model, a test strategy, a scope trim — is its own.

- **`scripts/run-roadmap.sh` is the unattended loop.** It calls `claude -p "/sdlc:run-roadmap"` once
  per task, so each task starts with a clean context and ends with its own commit:

  ```shell
  plugins/sdlc/scripts/run-roadmap.sh --max-tasks 5
  ```

  It refuses to start outside git, on a dirty tree, with a log directory git would commit, or on a
  non-interactive shell without `--yes`. It kills a task that runs past `--timeout` along with
  everything that task started, stops when a task leaves uncommitted work behind, stops when the
  roadmap stops shrinking, and prints one line per task with the commit it produced. `--max-tasks`,
  `--keep-going`, `--roadmap`, `--model`, `--permission-mode`, `--dry-run`, and `--quiet` are the
  rest of it.

- **The command ends in one parsable line**, which is the interface between the two:

  ```
  RUN-ROADMAP-RESULT {"outcome":"completed","taskId":"AUTH-002","commit":"a1b2c3d","remaining":4,"nextAction":"continue","reason":""}
  ```

  Seven outcomes — `completed`, `deferred`, `handed-back`, `aborted`, `stop-run`, `no-work`, and
  `blocked` — and `nextAction` follows from the outcome mechanically, so the script never has to
  judge anything.

- **Every cap is hard, because nobody is watching.** One task per invocation, one plan revision, one
  fix cycle, one CTO ruling per stage, two per task, and one retry cycle per ruling. A cap with
  nothing left is a hand-back.

- **A run leaves a clean tree either way.** A finished task is committed with the ticket, its
  worklog, and the roadmap edit in the same commit. A deferred task's code is reverted and its record
  kept, so the next task starts where the last one did. Nothing is ever pushed.

### Changed

- **The interview always runs in `/run-roadmap`.** `/orchestrate` may skip it on a trivially
  unambiguous task because a person is there to catch what the skip missed. Nobody is there here, the
  brief is what the CTO rules on, and a task with no brief is a task whose assumptions nobody stated.

- **The end-to-end suite runs inside the gate**, not as a question at the end the way
  `/orchestrate-quick` asks it. There is no user to ask, and an unattended commit must not rest on a
  suite nobody ran.

- **The Codex subagent protocol names the CTO role and lifts one rule for it.** `$run-roadmap` is the
  single exception to its user-decision section: that workflow asks the user nothing, and the `cto`
  agent chooses on their behalf. Every other workflow keeps the approval rules exactly as they were.

## [0.48.0] - 2026-09-27

### Added

- **`diagrams` is the new skill, and the one place every rule about a picture lives.** A document
  earns a diagram when its **shape** is the fact — the parts and what connects them, the stages of a
  flow, the regions of a screen. Every diagram is one file in `<docs root>/diagrams/`, and the skill
  holds when to draw one, how, where it lives, how a document points at it, and when to delete it.

- **The skill ships its own builder, and the files are Obsidian `.excalidraw.md` drawings.** You
  write a small JSON spec — nodes, edges, regions, notes — and
  `scripts/excalidraw_md.py build spec.json <name>.excalidraw.md` writes the drawing. No agent
  hand-writes Excalidraw JSON:

  | Command | What it does |
  | --- | --- |
  | `build <spec> <file>` | A spec becomes a drawing, laid out, with labels and arrows bound to their shapes |
  | `wrap <scene> <file>` | An Excalidraw scene becomes a drawing |
  | `unwrap <file> <scene>` | A drawing becomes its scene again, to edit and wrap back |
  | `validate <file>` | Reports anything Obsidian would refuse: a missing section, a scene that does not parse, duplicate ids, an index out of order, a text element that is not mirrored, a binding that names nothing |

  The format is the one the Obsidian Excalidraw plugin writes — `excalidraw-plugin: parsed` in the
  frontmatter, `# Excalidraw Data`, a `## Text Elements` section mirroring each text element as
  `<text> ^<id>` so a vault indexes the drawing's words, and the scene as JSON in a `## Drawing`
  section commented out with `%%`. The builder gets the three things that are easy to get wrong
  right: a label is its own text element bound to its shape, an arrow binds to both ends so it
  follows what a person moves, and the fractional `index` values ascend.

- **The spec holds five layouts and one meaning per color.** `down`, `right`, `grid`, `layered`, and
  `none` for a shape placed by hand; blue for the normal part, green where work leaves, yellow for
  something holding state, red for a failure, violet for an outside party, grey for context. The
  reference pages map each of the nine kinds of diagram — flow, architecture, data flow,
  relationship, swimlane, sequence, entity relationship, class, mind map — onto that spec, and set
  the budget: under 20 elements, under 12 nodes, one shape per file.

- **A document references a drawing with a one-line caption** — `[Checkout parts](../diagrams/checkout.excalidraw.md)`
  in the repository, `![[checkout.excalidraw]]` in a vault, where the wikilink drops the final `.md`.
  **The prose stays complete without the picture**, because every agent in this plugin reads a
  document as text.

- **An ASCII diagram is the fallback, not the format.** Where `python3` is missing, the document
  carries an ASCII diagram instead. One shape never gets both, and a document never links a file that
  was not created.

### Changed

- **`design-doc` no longer mandates ASCII diagrams.** Its *Structure* section and its style rules
  now point at the `diagrams` skill, and the `/design` command loads that skill before it draws
  anything. `prd` and `ticket-board` each gained one line: a diagram goes in `diagrams/`, and the
  document's own content rules still hold inside the picture.

- **`diagrams/` is a folder of the docs root.** `product-docs` lists it beside `designs/`, keeps its
  name undotted in a vault, and reads it as a project-root fallback. `/scaffold` creates it, and
  `/plan` loads the skill with the rest.

## [0.47.0] - 2026-09-27

### Added

- **`glossary` is the new skill, and the one place every rule about a term lives.** A term is
  defined once, in `<docs root>/glossary.md`, under a `##` heading that holds the term and nothing
  else, with two or three sentences under it and the entries in alphabetical order. The skill holds
  all of it: where the project's vocabulary comes from, one term per concept, the domain word ahead
  of the code symbol, what to do when the product has no name for something yet, only load-bearing
  terms, and what an added, renamed, or dropped term costs.

- **Every other document links a term instead of defining it again** — the PRD, the design docs, the
  roadmap, and the tickets link the glossary heading at a term's first use in that document, then use
  the term plainly:

  | Destination | The link |
  | --- | --- |
  | repository or folder | `[workspace owner](glossary.md#workspace-owner)` — `../glossary.md#…` from `designs/`, `../../glossary.md#…` from a ticket folder |
  | vault | `[[glossary#Workspace owner]]`, with display text where the sentence needs another form |

  A repository anchor is the heading in lower case with each space as a hyphen, which is why the
  heading carries the term alone. Prose outside the docs root — a chat reply, a commit message, a
  review verdict, an agent's report — uses the term with no link, because there is nothing there to
  click.

- **`glossary.md` is a document of the docs root**, beside `prd.md`. `product-docs` lists it, gives
  it the `type: glossary` frontmatter and the `sdlc/glossary` tag in a vault, and reads it as a
  project-root fallback. `/scaffold` writes its stub in both shapes and offers to move a root-level
  `glossary.md` or `GLOSSARY.md` into the docs root like the other documents.

### Changed

- **Nothing restates the term rules.** `clean-writing`, `prd`, `design-doc`, `ticket-board`,
  `product-docs`, `/prd`, `/design`, `/plan`, the `feature-interviewer`, and the `code-reviewer` each
  name the `glossary` skill in one line and load it. `clean-writing` Rule 3 — *Use the project's
  ubiquitous language* — is now that pointer: the vocabulary source order and the
  one-term-per-concept rule moved into the new skill, whole.

- **The PRD chooses the terms; the glossary defines them.** The `prd` skill no longer says the PRD is
  where the ubiquitous language is defined. The PRD states the requirement, links the definition, and
  keeps the glossary in step when an update renames or drops a term.

- **No paragraph sign anywhere in the plugin.** `design-doc` used the section symbol for four
  cross-references. A design doc now cross-references by numbered heading — "see 3.5 Behavior" —
  inside a doc, and by relative filename between docs. The glossary joined the short list of
  documents a design doc may reference.

## [0.46.0] - 2026-09-27

### Changed

- **A rule is now written in exactly one skill, and the commands load it.** The same instructions
  were restated across the command files, each copy in slightly different words — which is how they
  drift apart. Two new skills take what had no owner, one existing skill is split, and every
  restatement is gone:

  | Rule | Was restated in | Now lives in |
  | --- | --- | --- |
  | Resolving the docs root (`.sdlc.json` → `root`/`kind`, else `.sdlc/`) | 18 files | `product-docs` |
  | Finding a ticket by its ID | 4 files | `ticket-board` |
  | `git mv` inside a working tree, plain `mv` outside one | 2 files | `ticket-board` |
  | Deleting a finished task's roadmap row | 2 files | `ticket-board` |
  | Spawn once, resume with `SendMessage` | 2 files | `agent-pipeline` |

- **`ticket-board` is the new skill for the board** — where a ticket lives, the three status
  folders, the epic that numbers it, the roadmap that holds only what is left, the `Assignee`
  field, and the worklog. It also names the **three transitions** every command shares, each
  writing the status field, the folder, and the roadmap row in one tool block: *Starting a
  ticket*, *Finishing a ticket*, and *Stopping without finishing*. The last one was previously
  spelled out twice in each orchestrator's failure handling; it is now one place, so an escalated
  task is left assigned to `user` with its reason written down by whichever command stopped.

- **`agent-pipeline` is the new skill for driving subagents** — spawn each role once and resume it
  with `SendMessage`, a fresh verification agent per run, concurrent calls in one tool block, the
  single JSON block and its one retry, thin spawn prompts, never duplicating the gating run, and
  the `completed` / `escalate` / `aborted` vocabulary. `/orchestrate-quick` used to open this
  section with "same as `/orchestrate`" and then restate it anyway.

- **`ai-planning-workflow` keeps only the hand-driven workflow** — the phases, the feedback
  checkpoint after each step, and the design agreement before UI work. It lost 165 lines of board
  rules to `ticket-board` and now points at it. This is what lets the orchestrators load the board
  rules at all: the phases they do *not* follow, such as waiting for approval after every step, no
  longer come attached.

- **The ticket template, the worklog template, and the ticket guidelines moved** to
  `skills/ticket-board/`, beside the rules that govern them. `/scaffold` copies the template from
  its new path.

- **`product-docs` is loaded by every command, not only in a vault.** It was already the owner of
  the docs-root rule, but each command resolved the root from its own summary and loaded the skill
  only when the destination was a vault — so the rule was written 18 times and the skill was the
  authority for none of them.

- **Each command now opens with the table of skills it loads** and keeps only what is its own: the
  stages, the gates, the questions it asks the user, its retry caps, and its own worklog-boundary
  table. `/orchestrate` and `/orchestrate-quick` can differ in six ways and still agree on what a
  ticket is.

- **The read-only agents resolve paths through `product-docs` too.** The interviewer, the planner,
  the plan reviewer, and the code reviewer each carried their own one-line copy of the docs-root
  rule; all four now load the skill, which they already had the `Skill` tool for.

## [0.45.0] - 2026-09-27

### Added

- **A ticket in flight keeps a worklog beside it.** When an orchestrator starts a task it writes
  `tickets/in-progress/<ID>-<slug>.worklog.md` next to the ticket, and appends one entry per
  stage as the pipeline runs:

  ```markdown
  ## 2026-09-27 14:12 — coding · implement

  - Put the retry in the HTTP wrapper, not in each caller — the policy is inherited, not repeated.
  - Left the cache out, which the plan left open: the endpoint already sits behind the CDN.
  ```

  The ticket says what to build; the worklog says what was decided while it was built — the
  direction the plan settled on and the approach it turned down, the issues the review sent back,
  the code-level calls the plan left open, what the verification found. None of that used to
  survive: a plan, a review verdict, and a test run lived in one session's context and went with
  it, so a task picked up a week later, or after an escalation, started from the diff.

  - **The orchestrating command is the only writer.** The agents report their decisions and it
    writes them down, so the file has one writer and the two concurrent stages — the interview
    beside the scout, verification beside the code review — cannot lose each other's entry. The
    read-only agents stay read-only.
  - **Decisions and outcomes only**, one line each. Never the plan in full, never code, never a
    restatement of the ticket, never pasted command output. An entry that is written is never
    rewritten: a decision that turns out wrong becomes a new entry saying so.
  - **Every exit writes one**, including an escalation or an abort, so the next session reads the
    worklog to learn where the task stopped and why.
  - **It moves with the ticket into `done/`**, and is never deleted: the finished ticket and its
    worklog together are the record of the task.
  - **The shape ships as a template**, at
    `skills/ticket-board/assets/worklog-template.md`, and the `product-docs` skill holds
    the vault version of its header — `type: worklog`, and the ticket as a wikilink.

- **Every ticket carries an `Assignee` field**, under `Status`, naming who holds the work right
  now: an agent's name while that agent works (`implementation-planner`, `coding`,
  `verify, code-reviewer` when two hold it at once, `plan-reviewer (correctness)` when one role
  runs twice with different lenses), the command or skill name when a session does the work itself
  instead of delegating it, `user` when a run escalates and a person has to act, and `—` when
  nobody does. Whoever writes the status writes the assignee in the same edit, so the two never
  disagree, and in a vault it is the `assignee` property — queryable in Bases or Dataview beside
  `status`. A ticket with no `Assignee` field is unassigned, and the field is added the next time
  that ticket is written.

### Changed

- **The ticket template's `## Iteration Log` section is gone.** It recorded the same thing the
  worklog does, in the ticket, where it grew between the acceptance criteria and the next reader.
  The `ai-planning-workflow` skill's feedback checkpoint now appends a worklog entry instead, so
  the hand-driven workflow and the agent pipeline write one record in one place.
- **The coding agent's JSON block gained `decisions`** — the code-level calls it made that the
  brief left open, one line each with the reason. It is what the orchestrator writes into the
  `coding · implement` entry, so a later reader learns them without re-deriving them from the
  diff. The agent reports a choice there when another competent engineer would plausibly have gone
  the other way, and leaves out what the codebase's conventions already settled.
- **`/whats-next` reports who holds each task in flight** and quotes the last line of its worklog,
  so a task that escalated says where it stopped. A task assigned to `user` leads the report:
  it is the one thing that needs somebody to act rather than to start something new.
- **`/code` and `/review` append one entry** when the ticket they were handed already has a
  worklog, and change nothing else — they create no worklog, write no status, and touch no
  assignee, because they do not own the board.
- **`/plan` writes a ticket unassigned**, with no worklog: the work has not started.
- **`/scaffold` creates no worklog** — there is no ticket to put one beside yet — and its tree
  now shows where one appears.

## [0.44.0] - 2026-09-14

### Changed

- **The roadmap holds the work that is left, and a finished task is deleted from it.** The file
  used to keep every task forever: a completed row kept its `✅ **Completed**` marker, and each
  task also carried a `###` detail section repeating the description and the acceptance criteria
  its ticket already held. A roadmap after a few months of work was mostly history, and the
  tasks that were left were hard to find in it. The shape is now one table row per task and
  nothing else:

  | ID | Task | Status | Depends on | Ticket |
  | --- | --- | --- | --- | --- |
  | AUTH-002 | Session timeout | ⬜ **Pending** | — | `AUTH-002-session-timeout.md` |

  - **Three statuses**, not four — pending, in progress, blocked. There is no completed status,
    because a completed task leaves the file.
  - **No `###` detail section, no description, no acceptance criteria.** Those live in the
    ticket, which every command opens anyway, so they are written once instead of twice.
  - **A finished task is deleted**, in the same step that marks its ticket `Completed` and moves
    it into `tickets/done/`: the row goes, the task's ID goes out of every other row's
    `Depends on` cell, and the epic's whole section goes once its last row does. The ticket in
    `done/` is the record of what was built, so nothing is lost.
  - **A `Depends on` cell lists outstanding blockers only**, so `—` now means ready to start —
    no cross-checking a list of completed IDs to find out.
  - **Corrections go forward, never backward.** When finished work changes what a *remaining*
    task has to do, the orchestrators rewrite that task's row and its ticket. A constraint that
    governs a whole epic becomes one `**Note**:` line under it, deleted once it no longer
    applies. Nothing is ever added to report on work that has already landed.

  `/plan` writes the new shape, `/orchestrate` and `/orchestrate-quick` delete the row instead
  of marking it completed, `/whats-next` sorts every row into in flight, ready, or waiting with
  no done bucket, and `/scaffold` writes the new stub. The `ai-planning-workflow` skill holds
  the rules.

- **`/scaffold` offers to clean a roadmap that still holds finished work.** Like the other
  migrations, it needs an explicit yes, and it says first that the roadmap keeps no history
  afterwards. It deletes the completed rows and their detail sections, drops those IDs from the
  `Depends on` cells, folds each remaining detail section into the ticket that should hold it —
  never deleting the only copy of a pending task's criteria — and adds the `Ticket` column. A
  row marked completed whose ticket is not in `done/` stays, and the disagreement is reported
  rather than resolved.

- **Every reader tolerates the older shape.** `/orchestrate`, `/orchestrate-quick`, and
  `/whats-next` still read a roadmap with completed rows and detail sections, take a description
  from the detail section when a task has no ticket, and name `/scaffold` as the way to clean
  the file up.

## [0.43.0] - 2026-09-14

### Added

- **`/whats-next` — what can be worked on right now.** The roadmap already held the answer, but
  reading it meant opening the file, following every `Depends on` cell, and checking which
  tickets sit in `in-progress/`. The command does that and reports it:

  - **In flight** — a task whose status is in-progress, blocked, or in review, or whose ticket
    sits in `in-progress/`. A blocked task carries its blocker in the ticket's own words.
  - **Ready to start** — pending, with every dependency completed. The first in roadmap order is
    marked `← start here`, and each ready task shows its acceptance criteria.
  - **Waiting** — pending, with at least one dependency not completed, and the IDs it waits on.

  It is **read-only**: it writes no file, moves no ticket, changes no status, and starts nothing.
  It ends by naming the next command — `/orchestrate` when something is ready, `/plan` when the
  roadmap has nothing left to build.

  Two judgment rules it states out loud: a dependency counts as satisfied only when it is
  **completed**, not when it is in progress; and the ticket folder wins over the roadmap marker
  when the two disagree, which it reports in one line instead of fixing. `$whats-next` is the
  Codex entry point.

  `/whats-next AUTH` narrows the report to one epic.

## [0.42.0] - 2026-09-10

### Added

- **The product documents can live in an Obsidian vault.** `/scaffold` now asks where the
  **docs root** goes: in the repository as `.sdlc/`, which stays the default and the
  recommendation, or in a folder outside it. Point it at a vault and it writes the structure
  there, then writes a `.sdlc.json` pointer file at the project root:

  ```json
  {
    "root": "~/Vaults/Personal/Acme",
    "kind": "vault"
  }
  ```

  Every command and agent resolves that pointer file before it reads anything, so `/plan`,
  `/orchestrate`, `/orchestrate-quick`, `/prd`, `/design`, and `/review` work against the vault
  exactly as they work against `.sdlc/`. A ticket still moves from `todo/` to `in-progress/` to
  `done/` as the orchestrator builds it. `kind` is `repo`, `folder`, or `vault`; only `vault`
  changes how a document is written.

- **`product-docs` skill** — the one place that says where the documents live and how each
  destination writes them. It holds the resolution order (pointer file, then `.sdlc/`, then the
  project root), the pointer-file fields, and the Obsidian conventions:
  - **No folder in the docs root starts with a dot**, because Obsidian hides those. The docs
    root is named after the product, and it is always a folder inside the vault, never the
    vault root.
  - **Every field a document prints under its title becomes a frontmatter property** —
    `**Status**: In Progress` becomes `status: In Progress` — beside a `type` and a `tags`
    property the plugin adds. The property is the record the commands rewrite; the status
    values are unchanged.
  - **A reference to another document becomes a wikilink** — `[[AUTH-001-user-login]]`,
    `[[prd]]` — which Obsidian resolves by name, so a link survives the ticket moving between
    status folders. A code path, a command, and a URL are left alone.
  - **`git mv` and `.gitkeep` apply only inside a git working tree.** A vault usually is not
    one, so a ticket moves with a plain `mv` and no `.gitkeep` is written.

### Changed

- **Every command, agent, and skill resolves the docs root instead of hardcoding `.sdlc/`.**
  `/scaffold`, `/plan`, `/prd`, `/design`, `/review`, `/code`, `/orchestrate`,
  `/orchestrate-quick`, the `feature-interviewer`, `implementation-planner`, `plan-reviewer`,
  and `code-reviewer` agents, and the `ai-planning-workflow`, `design-doc`, `prd`,
  `frontend-design`, and `clean-writing` skills all read `.sdlc.json` first and fall back to
  `.sdlc/`. A project with no pointer file behaves exactly as before.

- **`/scaffold` warns before a move that leaves the repository.** `git mv` cannot move a file
  into a folder git does not track, so migrating a root-level `prd.md` into a vault loses its
  history. The command says so before it offers the move, and uses a plain `mv` when the user
  agrees.

## [0.41.0] - 2026-09-09

### Changed

- **`/orchestrate` puts the task choice to the user, and asks about end-to-end tests.** Step 2
  used to pick the first pending task in roadmap order and ask the user to confirm it. It now
  lists every pending task whose dependencies are satisfied, then puts **one `AskUserQuestion`
  call with two questions**: which of the candidates to build — roadmap order still leads, as
  the recommended option — and whether the task gets end-to-end tests. Both answers arrive in
  one round trip, because a round trip with a person is the slowest step in the pipeline.

  The end-to-end answer is carried as the `e2eDecision`: it is written into the **Decisions**
  block beside the ticket, and one line of it goes into the planner's scout prompt, so the
  plan's test section follows the user's answer instead of the planner's guess. A **yes** on a
  project with no suite means the plan stands one up. The interview may still be skipped; the
  Decisions block is written either way.

  `$orchestrate` in Codex asks the same two questions in prose, because a Codex session has no
  `AskUserQuestion` tool.

- **`/orchestrate-quick` states the end-to-end decision instead of guessing it.** The short
  pipeline still asks the user nothing — that is what it is for — but it no longer leaves the
  question open: `e2eDecision` defaults to **no e2e**, goes to the planner as a line in its
  prompt, and is named in the report so the user knows what was not written. The task itself
  overrides the default when it asks for an end-to-end test by name. When the call needs making
  rather than assuming, `/orchestrate` is the command that asks.

## [0.40.0] - 2026-09-06

### Added

- **`frontend-design` skill and `/frontend-design` command.** A change the user will see is now
  agreed before it is built. The skill reads the product documents and the codebase's existing
  design system, publishes a static mockup as an Artifact — every state, the small screen, and
  placeholder data — and iterates with the user until they agree. It then records what was
  agreed, so the person or agent who writes the code has the decisions and not only the picture.
  It writes no production code.

  In Codex, `$sdlc:frontend-design` runs the same skill and saves the mockup as a local HTML
  file, because a Codex session has no Artifact tool.

### Changed

- **`/code` agrees the design before it codes a visible change.** A new stage runs the
  `frontend-design` skill in the main session when the request adds or changes a screen, a
  component, a layout, or a flow, and only spawns the coding agent once the user agrees. The
  stage runs in the main loop because the coding agent can neither publish an Artifact nor talk
  to the user. It is skipped, in one stated line, for an invisible change, a copy or
  one-property style fix, a screen the existing components already decide, a design the user has
  already agreed, or when the user says to skip it.

## [0.39.0] - 2026-09-04

### Changed

- **The plugin is now called `sdlc`, and its project folder is now `.sdlc/`.** The old name
  `clean-architecture` described one of the skills inside the plugin, not what the plugin does.
  The plugin holds a full software development lifecycle: a PRD, design docs, a roadmap of
  epics, tickets, and the plan → review → implement → verify workflow that turns them into
  code. `sdlc` is that.

  Three names change:

  | Before | After |
  | --- | --- |
  | `/plugin install clean-architecture@husdeli-skills` | `/plugin install sdlc@husdeli-skills` |
  | `$clean-architecture:<skill>` | `$sdlc:<skill>` |
  | `.clean-architecture/` | `.sdlc/` |

  The skills themselves keep their names: `clean-fullstack-architecture`, `clean-writing`,
  `ts-clean`, `react-clean`, and `clean-tanstack-start` are unchanged.

  **This breaks existing installs and existing projects.** Reinstall the plugin under its new
  name, and rename the folder in each project that has one:

  ```shell
  git mv .clean-architecture .sdlc
  ```

  Nothing inside the folder changes — the same `prd.md`, `designs/`, `roadmap.md`, and
  `tickets/` are read from the new path.

## [0.38.0] - 2026-09-04

### Changed

- **Every ticket belongs to an epic, and the epic's code prefixes its ID.** Ticket numbers ran
  in one project-wide sequence (`SW-001`, `SW-002`, …). Two branches planning two unrelated
  features both took the next free number, both wrote `SW-004-<slug>.md`, and the merge kept one
  ticket and lost the other. Nothing in the numbering said which feature a ticket belonged to
  either.

  An **epic** is now a named group of tasks that deliver one feature. It carries a short
  uppercase code, that code prefixes every ticket ID under it, and **the numbering restarts at
  001 in each epic**:

  ```
  tickets/todo/         AUTH-001-user-login.md
  tickets/in-progress/  AUTH-002-session-timeout.md
  tickets/done/         BILLING-001-invoice-export.md
  ```

  Two branches planning separate features write into separate number spaces, so each adds a
  first ticket and neither overwrites the other.

  **`roadmap.md` is the list of epics.** It holds one `## <CODE> — <epic name>` section per
  epic, and each section holds its own task table and its `###` detail sections. A new epic
  appends a section, so two branches change different parts of the file. A dependency may still
  name a task in another epic: every ID is unique across the project, because every epic code
  is.

  `/plan` names the epic in its approval gate before it writes anything — the existing one the
  request belongs to, or a new code it proposes — then appends its rows under that epic's
  section and touches no other. It reads the next number out of the files, globbing every status
  folder for `<CODE>-*.md`, `done/` included. The ticket template gains an `**Epic**` field.
  `/orchestrate` and `/orchestrate-quick` read every epic section, and break a tie between
  ready tasks by roadmap order instead of by lowest ID, which no longer compares across epics.

  **A project on the old scheme keeps its IDs.** Nothing renumbers a ticket on its own, and
  `/plan` continues whatever scheme it finds. `/scaffold` now offers the migration: it proposes
  an epic grouping for the existing tasks, shows the full old-ID-to-new-ID table, and only after
  an explicit yes renames the tickets with `git mv`, regroups the roadmap, and fixes every
  inbound reference. It says first what the rename costs, because a branch citing an old ID
  stops finding the file.

## [0.37.0] - 2026-09-03

### Added

- **A code reviewer, and a `/review` command that runs it.** The plugin reviewed the plan and
  then never looked at the code. `plan-reviewer` judged a proposal, `verify` ran the commands,
  and a task reached `Completed` on a green suite alone. A suite says nothing about a missed
  acceptance criterion, a service that returns a DTO, or an opportunistic refactor nobody asked
  for.

  The new **`code-reviewer`** agent reads the change itself — it runs `git diff` and reads every
  changed file whole, not only the hunks — and returns `APPROVED` or `CHANGES_REQUESTED` with an
  issue per defect, each carrying its file and line. Its checklist covers the acceptance
  criteria, correctness, scope, plan adherence, the four coding skills, the codebase's
  conventions, the PRD and the design docs, error handling, tests, secrets, and dead weight. It
  writes no code, and it never runs the test suite.

  It also has to confirm what it reports. A false finding sends the coding agent to change
  working code, so an issue is only written down after the file is open and the thing claimed
  missing has been grepped for. A finding that cannot be confirmed is **minor** and says what
  went unchecked. Taste is not a finding: only a **critical** or **major** issue blocks, and a
  change with minor issues alone is `APPROVED` with recommendations.

  **`/review`** runs it on its own — the uncommitted changes by default, or a path, a branch, a
  commit range, or a ticket you name. It reports the verdict first and the defects after. Add
  `fix` and it hands the blocking issues to the coding agent and re-reviews the result once;
  without that word it reads and stops, because fixing code somebody asked you to read is not
  yours to decide. `$clean-architecture:review` is the Codex entry point.

### Changed

- **Both orchestrators review the code at their verify stage.** The stage now spawns `verify`
  and `code-reviewer` **in one tool block**. They answer different questions about the same
  finished change — "does it pass?" and "is it the right code, and all of it?" — and neither
  needs the other's answer, so the review runs inside the e2e suite's wall-clock and costs
  nothing. The reviewer is not started earlier, during implementation: the files are mid-flight
  then, and a review of half-written code is noise.

  The gate is now both halves. A task is marked `Completed` only when the commands pass **and**
  the verdict is `APPROVED`. Failures and blocking issues go to the coding agent in **one**
  message, and the existing single fix cycle covers them together. Verification always re-runs
  after a fix — the fix changed code, so a suite that was green before proves nothing now — and
  the review re-runs only when it was the half that blocked.

  Unlike the plan review, the code review has **no skip gate**: it is the last thing between a
  change and a task marked complete. `/orchestrate` scales its model by the same high-risk test
  it already uses for the plan review — opus for a new public API, a new dependency, or more
  than five files touched, sonnet otherwise. `/orchestrate-quick` keeps one sonnet reviewer,
  the way it keeps one sonnet plan reviewer.

  The code reviewer is **persistent**, like the planner, the plan reviewer, and the coding
  agent: spawned once, resumed with `SendMessage` for the re-review. `verify` stays the one
  role spawned fresh every run.

- **`verify` says what it is not.** Its definition now states that a `code-reviewer` runs beside
  it on the same change, that its answer is "does it pass?" and nothing else, and that it must
  never widen a run to compensate for what a review would catch.

- **`/code` names what nobody ran.** Its report already listed the gating commands that went
  unrun; it now says that nobody read the change back either, and offers `/review` for a read of
  the change on its own beside the existing `/orchestrate-quick` offer for the full gate.

## [0.36.0] - 2026-08-31

### Changed

- **Design docs live in their own folder: `.clean-architecture/designs/`.** One file per
  subject was the right shape, but every one of those files sat beside `prd.md` and
  `roadmap.md` in the top folder. A project with a dozen subjects buried the two documents a
  reader opens first, and nothing said where a new design doc belonged.

  Each kind of document now gets its own folder once there can be more than one of it.
  `prd.md` and `roadmap.md` stay at the top, because there is exactly one of each. The design
  docs move into `designs/`, the way tickets already sit in `tickets/`:

  ```
  .clean-architecture/
    prd.md
    roadmap.md
    designs/overview.design.md, checkout.design.md, event-ingestion.design.md, …
    tickets/todo/, in-progress/, done/
  ```

  The file names do not change: `<subject>.design.md`, the subject and nothing else. The docs
  are siblings in one folder, so they still cross-reference each other by file name alone. A
  doc that names the PRD in its `Related` header now writes `../prd.md`.

  `/scaffold` writes `designs/overview.design.md`, creates `designs/` even when it stays
  empty, and offers to `git mv` loose `*.design.md` files into it — alongside the existing
  offer to rename a lone `design.md`, which now lands on `designs/overview.design.md`.
  `/design` and `/plan` list `designs/*.design.md` before writing. The interviewer, the
  planner, and the plan reviewer read the docs there.

  **A project on an older shape keeps working.** Every reader falls back to `*.design.md`
  files directly in `.clean-architecture/`, then to a single `design.md` in the folder or at
  the project root. Nothing moves without an explicit yes.

## [0.35.0] - 2026-08-31

### Changed

- **Design docs are one file per subject: `<subject>.design.md`.** A single `design.md` made
  every design compete for one file. The doc grew until nobody read it whole, a change to one
  subject touched the same file as every other, and the name said nothing about what was
  inside.

  A design doc now covers one subject and carries its name — `checkout.design.md`,
  `event-ingestion.design.md`, `app-shell.design.md` — all beside `prd.md` in
  `.clean-architecture/`. The name is the subject, never the document: not `design-billing.md`,
  not `billing-design.md`. `overview.design.md` is the optional entry point that names the
  parts of the whole solution and points at the rest. Docs cross-reference each other by file
  name.

  The `design-doc` skill's "when to split" guidance became "choosing the subject": splitting is
  the convention now, not a judgment call at the end, so the skill says how to pick the subject
  before the first line and names the three signs that a second doc has started — a section the
  rest of the doc does not depend on, the same design restated for a second reader, and a
  subject that needs "and" to say what it covers.

  `/scaffold` writes `overview.design.md`, writes it only when the project has no design doc at
  all, and offers to `git mv` a lone `design.md` onto the new name. `/design` lists
  `*.design.md` before writing and updates the matching doc in place. `/plan` updates the docs
  whose subjects the request touches. The interviewer, the planner, and the plan reviewer list
  `*.design.md` and read the ones their task touches.

  **A project on the old shape keeps working.** Every reader falls back to a single
  `design.md`, in the folder or at the project root, and nothing renames it without an explicit
  yes.

## [0.34.0] - 2026-08-31

### Changed

- **The `design-doc` skill now specifies a solution, not a user interface.** Every part of the
  skill assumed the subject was a screen: the per-surface pattern ran layout → content →
  states → responsive, the altitude rule was written against hex values and font families, and
  the states table asked for "Appearance". A design for a queue, a permission model, or an
  integration had nowhere to go, so the skill either produced a UI doc for a non-UI subject or
  was skipped.

  The subject is now anything a team designs — a system, a service, a data flow, an
  integration, a background job, a rule, or a screen — and the skill says outright that a user
  interface is one case, not the default. The pattern generalizes to structure → behavior →
  states → variation and limits, with **Behavior** as the new center: one unit of work followed
  from where it enters to where it leaves, so a reader can trace a complete path through the
  solution. The states table asks what happens rather than what it looks like, and names the
  failures worth covering — invalid input, a missing permission, an unavailable dependency, a
  duplicate. A table of common subjects shows what fills each section for a system, a flow, an
  integration, a rule, and a screen.

  The altitude rule generalizes with it. The test is no longer pixels: a decision belongs to
  the part that owns it when it can change without a neighbor observing the difference. Naming
  a technology or a number is allowed when that choice *is* the design decision and changes
  observable behavior — a store that guarantees ordering, a retry budget of three attempts —
  and stays qualitative when it is not.

  `/design`, the `/scaffold` design stub, the `/plan` document stage, the Codex entry point,
  and the three agents that read `design.md` follow the same wording. `/design` takes a system,
  a service, a flow, an integration, or a screen as its target.

## [0.33.0] - 2026-08-30

### Changed

- **Codex and Claude Code no longer share a skills directory.** Every `SKILL.md` under a plugin's
  `skills/` folder is visible to Claude Code — its manifest `skills` field only *adds* directories
  to that scan, it cannot subtract one — so the six Codex entry points that wrap a Claude command
  (`orchestrate`, `orchestrate-quick`, `code`, `plan`, `scaffold`, `explain`) sat in a Claude
  session's skill index describing a runtime that was not running. Nothing but a name collision
  with the same-named command kept them out of the way, and a collision is not a guarantee.

  The six moved to a new `codex-skills/` folder, and `.codex-plugin/plugin.json` points its
  `skills` field there. Claude Code scans `skills/`, which now holds the eight shared skills and
  not one line of Codex instruction. The split is structural: a Claude session cannot reach a
  Codex file, whatever the resolution order does.

  Codex keeps every skill it had. `codex-skills/` also holds a short entry point for each shared
  skill — `prd`, `design-doc`, `ai-planning-workflow`, `clean-writing`,
  `clean-fullstack-architecture`, `ts-clean`, `react-clean`, and `clean-tanstack-start` — that
  names when the skill applies and then reads the one real copy in `skills/`. The rules live in
  exactly one file, as before.

- **The orchestration skills no longer force a Codex protocol read.** `$orchestrate`,
  `$orchestrate-quick`, `$code`, and `$plan` each opened by ordering the agent to read
  `references/codex-subagents.md` completely, and then named that protocol a second source of
  truth beside the shared command. The same `SKILL.md` files load in Claude Code, where the
  protocol translates tools that are already correct — so every run paid for a document that
  described another runtime, and the "protocol overrides Claude-only tool syntax" line invited
  the agent to reach for `collaboration.spawn_agent` in a session that has the `Agent` tool.

  The read is now conditional. Each skill says to run the workflow with the subagent, file, and
  user-input tools of the current runtime, and adds one line: in a Codex session, also read the
  protocol before creating a subagent. The shared command in `commands/` is the single source of
  truth for stages, gates, and limits in both runtimes.

  Codex behavior is unchanged. The protocol file stays where it is, keeps every rule, and is
  still required reading there — a Codex session that skips it has no `Agent` tool to fall back
  on.

- **Two descriptions dropped a runtime from their text.** `$orchestrate` and `$orchestrate-quick`
  described themselves as driving a task "with persistent Codex subagents" while also serving
  Claude Code. Both now say "with persistent subagents". The `$name` and `/name` equivalence
  stays, because that is the part a Codex user needs.

## [0.32.0] - 2026-08-30

### Added

- **Status folders for tickets.** Every ticket used to sit in one flat `tickets/` folder, and the
  only way to see what was waiting, what was being built, and what had shipped was to open the
  files or read the roadmap table. The tickets folder now holds three subfolders — `todo/`,
  `in-progress/`, and `done/` — and a ticket moves between them as the work progresses. A
  directory listing is now the board.

  The folder never becomes a second source of truth. The `**Status**` field inside the ticket
  stays the record, and the file moves in the same step that rewrites that field, so the two
  cannot drift apart. Five status values map onto three folders: `Not Started` is `todo/`,
  `Completed` is `done/`, and `In Progress`, `Blocked`, and `Review` all sit in `in-progress/`,
  because all three mean the work has started and has not shipped. Moves use `git mv`, so a
  ticket keeps its history.

  Because a ticket's path now changes, nothing may store one. Every reader finds a ticket by its
  ID instead — `tickets/*/<ID>-*.md` first, then `tickets/<ID>-*.md` — and the roadmap cites its
  ticket by file name rather than by a path a later move would invalidate.

  A project that already keeps its tickets in one flat folder keeps working unchanged. The
  commands detect the flat layout, skip the move, and write the status field alone. `/scaffold`
  offers to sort a flat folder into the three status folders with `git mv`, and asks first — like
  every other move it offers.

### Changed

- **`/scaffold` creates the three status folders**, each with a `.gitkeep`, since git does not
  track an empty directory. Its roadmap stub cites a ticket by file name, and names the three
  folders so a reader knows where to look. The ticket template stays at the top of `tickets/`,
  outside the status folders: it is a template, not a ticket, so it never moves.
- **`/plan` writes every new ticket into `tickets/todo/`.** It already refused to set a status
  past `Not Started`; it now also refuses to move a ticket out of `todo/`. Its collision check
  reads every status folder before it writes, because a completed ticket sits in `done/`.
- **`/orchestrate` and `/orchestrate-quick` move the ticket at both status boundaries.** Marking
  In Progress moves it into `in-progress/`; marking Completed moves it into `done/`. An escalated
  or aborted run leaves the ticket in `in-progress/`, matching the status it leaves behind. A
  Decisions brief written when no ticket exists lands beside the ticket it serves, and moves with
  it.
- **The `ai-planning-workflow` skill holds the convention** — the folder layout, the status
  mapping, the `git mv` rule, the lookup order, and the flat-folder fallback. The commands state
  the operational rule and point there.

## [0.31.0] - 2026-08-30

### Added

- **`/plan` — the intake command that fills the roadmap.** Every document this plugin reads had
  a writer except the two that drive the work. `/prd` wrote the PRD, `/design` wrote the design
  doc, `/scaffold` wrote a roadmap holding one placeholder row, and `/orchestrate` consumed a
  roadmap somebody had to fill by hand. `/plan` closes that gap: it takes a request in plain
  words and leaves behind an updated PRD, an updated design doc, ordered roadmap tasks, and one
  ticket per task, ready for `/orchestrate` to pick up.

  It runs an interview first. The `feature-interviewer` agent reads the product docs, explores
  the codebase, and researches the topic on the web while the command reads the same documents
  itself for the vocabulary, the affected surfaces, and the roadmap's ID scheme — both calls go
  out in one tool block, so the research costs no wall-clock. The open decisions come back to
  the user through `AskUserQuestion`, and the answers become the ticket's `Decisions` section,
  which is the one place a chosen library may be named.

  One approval gate stands in front of every file write: the command presents the PRD and design
  sections it would touch and the roadmap rows it would add, and waits. After the yes, it writes
  in dependency order — PRD, design doc, roadmap, tickets — so each document takes its vocabulary
  from the one before it. Three rules keep the documents from drifting into each other: the link
  runs one way (a ticket cites a PRD area code, never the reverse), tickets stay at what-not-how
  because the planner inside `/orchestrate` decides the how, and every status this command writes
  is a starting status — pending in the roadmap, `Not Started` in the ticket. A request that
  needs no document at all is handed to `/code` before the interview ever runs.

- **`$clean-architecture:plan` for Codex** — `skills/plan/`, the Codex entry point that reads the
  same `commands/plan.md` and the subagent protocol, plus its `agents/openai.yaml` interface.

### Changed

- **The Codex subagent protocol covers `commands/plan.md`** as well as the two orchestrate
  commands and `commands/code.md`. It maps `/plan` to `$plan`, states that invoking `$plan` is
  not approval for the breakdown it proposes, and requires the session to stop rather than plan
  from memory when no collaboration tools are available.

## [0.30.0] - 2026-08-27

### Added

- **`/code` — the direct implementation path.** The plugin had two ways to write code, and both
  ran a pipeline: `/orchestrate` (interview → plan → review → implement → verify, five agents)
  and `/orchestrate-quick` (plan → review → implement → verify, four). A fix or a small feature
  paid for a planner and a reviewer it did not need. `/code` runs one agent — the same `coding`
  agent the pipelines use — with no plan in front of it. The command stays thin on purpose: the
  agent already loads `clean-fullstack-architecture`, `ts-clean`, `react-clean`, and
  `clean-tanstack-start` from its own definition, so a spawn prompt that restated them would
  re-pay that text on every spawn.

  The command has one guard against becoming a worse orchestrator. When the request turns out to
  carry open product or architecture decisions, or to span many files in an order that matters,
  it names `/orchestrate` or `/orchestrate-quick` and stops instead of improvising a plan. Its
  report also names every gating command that nobody ran, because no verify agent stands behind
  it — the coding agent's targeted self-check is the only check.

- **`$clean-architecture:code` for Codex** — `skills/code/`, the Codex entry point that reads the
  same `commands/code.md` and the subagent protocol, plus its `agents/openai.yaml` interface.

### Changed

- **The `coding` agent no longer requires a plan.** Its input was an approved implementation plan,
  and its first rule forbade deviating from one — so a request arriving without a plan left the
  agent with nothing to obey. Its input is now a **work brief** in one of two shapes: an approved
  plan from either orchestrator, or a request sent with no plan. With a plan, the direction is
  settled and the old rule holds. With a request, the agent breaks the work into items, finds the
  files, and chooses the approach itself, and the request's scope is the boundary it must not
  cross. Acceptance criteria became optional in both shapes: when the brief carries none, the
  agent derives them and reports what it assumed. One rule is new — when no verify stage follows,
  the agent's targeted self-check is the only check, so it must name every gating command that
  nobody ran. The skills, the conventions, the comment cap, and the `json` contract are
  unchanged.

- **The Codex subagent protocol covers `commands/code.md`** as well as the two orchestrate
  commands, and maps `/code` to `$code`. Its `coding` task name already existed.

## [0.29.0] - 2026-08-25

### Added

- **File names now carry the layer.** `ts-clean` Rule 1 gains dot notation for the modules that
  fill a role the architecture names: `<subject>.<role>.ts` — `user.service.ts`,
  `user.repository.ts`, `user.adapter.ts`, `user.dto.ts`, `user.model.ts`. The export keeps its
  own name, so `user.service.ts` still exports `UserService`; what changes is that a directory
  listing reads as a layer map, one resource's files sort together, and lint rules or codegen get
  a glob to match a layer on. The rule is deliberately narrow: a plain module keeps a plain name
  (`parseInvoice.ts`, `useUser.ts`, `UserCard.tsx`), an invented role (`user.utils.ts`,
  `user.manager.ts`) is the `utils.ts` bag with a dot in it, and a name that would need
  `.service.repository.ts` is two modules.

- **`clean-fullstack-architecture` carries the same rule** as a core principle, annotates its
  layer tree with the suffixes (`*.model.ts`, `*.adapter.ts`, `*.service.ts`, `*.dto.ts`), and
  validates it: every service, adapter, DTO, and model file has its role suffix, and no domain,
  component, container, or hook file was given one.

### Changed

- **`ts-clean` no longer mentions React.** The skill is framework-agnostic, but its text still
  said "or React component", pointed at `react-clean`, and used `lazy(() => import('./Editor'))`
  as its code-splitting example — so a reader on a Node or backend file was told about a
  framework that was not in play. All three are gone. The `.ts`/`.tsx` scope is unchanged, and
  `react-clean` still builds on `ts-clean` from its own side.

- **Every service, adapter, and model example was renamed to the new convention** —
  `services/UserService.ts` to `services/user.service.ts`, `adapters/userAdapter.ts` to
  `adapters/user.adapter.ts`, `models/presentation.ts` to `models/presentation.model.ts` — across
  `clean-fullstack-architecture`, its `dependency-rules.md` reference, and `react-clean`. Two
  kinds keep their plain names on purpose, and the examples now say so: domain logic, hooks,
  components, and containers, which are named after what they do, and a transport module that
  exposes no domain operation (`services/orpcClient.ts`).

## [0.28.0] - 2026-08-11

### Changed

- **Comments are now capped, not just discouraged.** The old rule said "default to zero
  comments" and then listed six kinds worth keeping, so generated code still arrived with a
  comment above every second block — more prose than a developer can keep true as the code moves.
  `ts-clean` Rule 3 now sets a hard budget: at most one or two comments in a file, one sentence
  each, never more than two lines. A third comment is narration, and the fix is better names.

- **A comment may no longer point at anything a reader cannot verify.** Three new entries on the
  delete-on-sight list: the history of finished work (a closed ticket, a pull request, a commit,
  a past refactor), pointers into the codebase (a file path, a line number, "see the other
  service"), and the internals of another module. Files move, lines shift, and a ticket id means
  nothing to whoever opens the file next year. A durable external source — a published spec
  section or an upstream bug — still qualifies; an internal ticket id does not.

- **Public API JSDoc is no longer a standing exception.** A summary block over a well-named
  export repeats the name. Document an export only when correct use needs a constraint the types
  cannot carry.

- **The rule now reaches every code-writing path.** `clean-fullstack-architecture` carries it as
  a core principle and a validation checkbox, and the `coding` agent states the cap directly
  instead of deferring the whole question to `ts-clean`. Its own examples no longer narrate their
  elided function bodies.

## [0.27.0] - 2026-08-10

### Added

- **Codex plugin support.** The repository now includes a Codex marketplace manifest and a
  `.codex-plugin/plugin.json` manifest. Codex can install the same plugin source as Claude Code.
- **Codex command entry points.** The new `scaffold`, `explain`, `orchestrate`, and
  `orchestrate-quick` skills provide Codex equivalents for the Claude Code slash commands.
  The existing `prd` and `design-doc` skills provide the other two command equivalents.
- **Codex subagent protocol.** Both orchestrators map the shared workflow to persistent Codex
  planners, reviewers, and coding agents. Each verification run uses a fresh Codex agent.

### Changed

- **The workflow now reads both project instruction formats.** Agents read applicable
  `AGENTS.md` and `CLAUDE.md` files, so each host keeps its native project conventions.
- **The TanStack Start skill now has valid YAML frontmatter.** Quoting its description lets the
  Codex plugin validator parse `Cache-Control: public` without changing the skill behavior.
- **Every skill now follows the shared frontmatter schema.** The document skills no longer use
  optional Claude-only argument hints, and every skill passes the Codex skill validator.

## [0.26.0] - 2026-08-09

### Added
- **`.clean-architecture/` — one home for the PRD, the design doc, the roadmap, and the
  tickets.** Until now each document had its own convention and its own default location: the
  PRD at the root as `PRD.md`, the design doc as `design.md`, tickets under a `tickets/`
  directory nobody named, and the roadmap wherever the user pointed. Five agents and four
  skills each re-stated where to look, and a project that used any of those names for
  something else collided silently.

  Every document now lives in `.clean-architecture/` at the project root: `prd.md`,
  `design.md`, `roadmap.md`, and `tickets/<ID>-<slug>.md`. The folder is named after the
  plugin, so it collides with nothing a project would already have, and it groups the
  documents a person edits by hand away from the source tree.

  **Existing projects keep working.** Every agent and command falls back to the project root
  when the folder does not exist, so a repo with a root-level `prd.md` needs no migration.

- **`/scaffold` — create the folder and its stubs.** Takes an optional product name. It
  writes `prd.md`, `design.md`, and `roadmap.md` carrying the exact headings each skill
  expects, plus `tickets/TEMPLATE.md` copied from the `ai-planning-workflow` template. It
  never overwrites a file that exists, reports each file as created or kept, and invents no
  product content — the stubs are shape, not requirements.

  When it finds a root-level `prd.md`, `PRD.md`, `design.md`, `roadmap.md`, or `tickets/`, it
  **asks** before touching them, and moves them with `git mv` so history survives. A file left
  in place still resolves through the fallback.

  It ends by naming the next step rather than running it: `/prd` first, because every later
  document takes its vocabulary from the PRD, then `/design`, then `/orchestrate`.

### Changed
- **Every doc-path reference now points at the folder.** `feature-interviewer`,
  `implementation-planner`, and `plan-reviewer` read `.clean-architecture/prd.md` and
  `.clean-architecture/design.md`; `/orchestrate` defaults its roadmap argument to
  `.clean-architecture/roadmap.md` instead of asking for a path; `/orchestrate` and
  `/orchestrate-quick` write ticket status to `.clean-architecture/tickets/<ID>-*.md`; the
  `prd`, `design-doc`, and `ai-planning-workflow` skills name the folder as the write target;
  and `clean-writing` takes the ubiquitous language from the folder's PRD and design doc.
- **The interviewer names `/scaffold` when the PRD or the design doc is missing**, instead of
  only reporting the gap.
- **A brief with no ticket file lands in `.clean-architecture/tickets/<slug>-brief.md`**,
  replacing the loose root-level `feature-brief.md`.

## [0.25.0] - 2026-08-08

### Added
- **`/explain` — plain-language explanation of what is happening.** `clean-writing` governs how
  an agent writes when it already decided what to say. It does not cover the case where the user
  stops and asks what is going on. That question arrives constantly — after a change lands, when
  a stack trace appears, when someone opens an unfamiliar file — and the default answer is a tour
  of the code written for the person who just read it.

  The command takes a target and explains it: a file, a function, an error, a diff, a branch, a
  system, or a term. With no target it explains the work just done in this session. It writes for
  a competent developer who has never seen the codebase, unless the target names another audience
  ("explain to a designer").

  Three rules carry it. **Read before you explain** — open the files, run the command, read the
  output, and state in one line any claim that rests on something unverified; never invent a
  symbol, a flag, or a number. **Answer, then mechanism, then consequence** — a short answer the
  reader can stop at, the steps in the order they happen, then what to do about it. **Plain
  language** — every term of art defined in the sentence that first uses it, behaviour explained
  rather than syntax narrated, and code used as an anchor (`file.ts:42`) rather than as the
  explanation, so the text stands up if every code block is deleted.

  The command permits one labelled comparison, and only to name something the reader has no word
  for yet. That is the single documented exception to `clean-writing` Rule 9 in this plugin; the
  rest of the rule — no idiom, no humour, no hedging — still applies.

## [0.24.0] - 2026-08-07

### Added
- **`clean-writing` — the standard for every output a person reads.** The plugin governed the
  code an agent writes and the documents it produces, but nothing governed the prose. An agent
  ends a task holding a plan, twenty files, and a dozen tool results, then writes a summary that
  is obvious only from inside that context. The reader was never in it.

  The skill sets four rules. **Land the context before the point** — one to three opening
  sentences naming what this is about, what triggered it, and what it means for the reader.
  **Write Simplified Technical English** — twelve applicable ASD-STE100 writing rules: one idea
  per sentence, 20 words for an instruction and 25 for a description, active voice with a named
  actor, one word for one meaning, the plain common word, noun clusters capped at three, no
  telegraphic style, no jargon or idiom or metaphor or hedging, specific quantities, vertical
  lists, warning before instruction. (The standard's 900-word approved dictionary is not
  available to an agent, so the skill says so rather than claiming compliance.) **Use the
  project's ubiquitous language** — domain terms taken from `prd.md`, `design.md`, `CLAUDE.md`,
  the ticket, then the code, one term per concept, never a coined synonym. **Give the answer
  before the reasoning** — verdict first, failure reported as failure, the ask on the last line.

  The skill governs prose only. Code, identifiers, file paths, commands, quoted tool output, and
  the agents' fenced `json` contract blocks are explicitly exempt and stay byte-exact.

  Invoked directly, it runs in **re-pitch mode**: the last message failed, so rewrite it from
  scratch, add the context that was skipped, halve the length, and do not defend the original.
  Adapted from Matt Pocock's `wait-what` skill.

### Changed
- **Every human-directed output in the workflow now routes through `clean-writing`.** Each of the
  five agents gained a "Writing the …" section naming the rules that bite hardest for its own
  artifact — the discovery brief, the plan, the review verdict, the implementation summary, the
  verification report. `feature-interviewer`, `implementation-planner`, and `verify` gained the
  `Skill` tool to load it; `verify` loads it only when something fails or is skipped, since a
  clean all-pass run has no prose to govern.
- **`/orchestrate` and `/orchestrate-quick` load it before the first stage that produces user-
  facing text.** The orchestrator is the only stage that talks to the person, so the rules cover
  the task presented for approval, every `AskUserQuestion` question and option label, the recorded
  Decisions, the completion report, and every escalation or abort.
- **`prd`, `design-doc`, and `ai-planning-workflow` build on it.** Each states the split: those
  skills decide *what belongs in the document*, `clean-writing` decides *how each sentence reads*.
  The `/prd` and `/design` commands load both.

## [0.23.0] - 2026-08-04

### Added
- **The services / DTO / adapters boundary in `clean-fullstack-architecture`.** The skill called
  services "adapters for external systems" and then showed one returning the API's response
  straight through as a domain type. That is the inversion in name only: whatever the backend
  returns becomes the domain's model, so a field rename upstream lands in the business logic, the
  hooks, and the components. Three rules close it.

  **A service is a class with static methods** — one per external resource, named after the file,
  never instantiated, internals `private static`. Not a bag of loose exported request functions.
  **A service owns its DTOs**: the shape the wire actually speaks lives in `services/dto/` as
  type-only leaf modules importing nothing, written unedited — no bending the DTO toward the
  domain, no widening a model to fit the wire. **A service never returns a DTO**; every public
  method returns a domain model, a primitive, or `void`.

  **Domain logic never names a DTO.** `models/` is redefined as *domain* models — the domain's own
  vocabulary, real `Date`s, unions instead of nullable flags — and `domain/` may not take, return,
  or cast to a wire shape, so the domain stays valid when the API changes.

  A new **`adapters/`** layer sits between them, with its own dependency-matrix row: the only kind
  of module where a DTO and a domain model appear in the same file. Adapters are pure and
  synchronous, do no I/O, close the gaps the wire leaves (date parsing, field renaming, collapsing
  `null`/`undefined`/`""`, deriving discriminants), and raise on a missing required field rather
  than handing `undefined` to the domain. `services/ → adapters/ → services/dto/` is not a cycle
  because DTO modules are leaves; an adapter importing a *service* is one, and is forbidden.

  The implementation workflow now separates "define the domain model" from "define the DTO" —
  deriving the model from the API response is how DTOs end up masquerading as domain models.
  `references/dependency-rules.md` gains the forbidden patterns (DTO in the domain, service
  returning a DTO, adapter doing I/O), edge cases (identical DTO and model, per-endpoint shapes,
  multi-endpoint composition, vendor SDK types, write-direction mapping, testing a static-method
  service, server functions), and a step-by-step migration for a service that currently returns
  raw responses.

### Changed
- **Dependency matrix, validation checklist, and the data-fetching example** updated for the new
  layer: an `adapters` row and column, five new checklist items, and the oRPC pattern reworked so
  the hook calls `SlideService.list(...)` instead of the oRPC client — the client is transport the
  service uses, not a service itself.
- **`react-clean` Rule 3 and `ts-clean` Rule 1** re-cut their service examples as static-method
  classes returning domain models (`UserService.ts` exporting `class UserService`), replacing the
  object-literal `userService` that contradicted the new rule.
- **`coding` and `plan-reviewer` agents** name the new rules explicitly, so the reviewer flags a
  service that isn't a static-method class, a method returning a DTO, a DTO named outside
  `services/`/`adapters/`, and response mapping done anywhere but an adapter.

## [0.22.0] - 2026-07-31

### Added
- **`/orchestrate-quick` command.** `/orchestrate` is built for a task nobody has thought
  through yet: it interviews the user, puts decisions to them with `AskUserQuestion`, gates the
  review on a risk profile, and can spend two Opus reviewers on one plan. For a scoped change or
  a ticket someone already reasoned about, that is several minutes of human latency and a review
  tier the task never needed — and the only way to skip it was to drive the agents by hand. The
  quick command runs the same core with the human-in-the-loop stages removed: **plan → one
  review → implement → verify**, no interview, no `AskUserQuestion`, no review-skip or
  high-risk gating. The review always runs, exactly once, with a single Sonnet reviewer; the
  planner's `riskProfile` is ignored because there is no gate left for it to drive.

  Everything that makes the pipeline correct is unchanged: persistent planner / reviewer /
  coding agents resumed with `SendMessage`, a fresh `verify` per run, the same one-revision and
  one-fix caps, the same `escalate`/`aborted` policy, and the same rule that a task is never
  marked complete unless verification passed. It takes a **task description** as readily as a
  roadmap path — approval is asked for only when it picked the task from a roadmap, since that
  is the one choice verification cannot catch. When a stage escalates because the task actually
  did need decisions, it says so and points at `/orchestrate` rather than improvising an
  interview.

  The reviewer pre-reads concurrently with the planner, as in `/orchestrate` — but here the
  overlap is free of the usual caveat: with no gate that can skip the review, a pre-read is
  never discarded.

### Changed
- **The plan reviewer can pre-read without a context pack.** Its two-turn mode assumed turn 1
  always carried the planner's context pack, which is true when the pack was produced during the
  interview — but `/orchestrate-quick` has no interview to overlap, so it starts the reviewer
  beside the planner, before any pack exists. Turn 1 now says plainly what to do in that case:
  find the code the task touches yourself and read it.

## [0.21.0] - 2026-07-31

### Fixed
- **The reviewer's verdict token matched nothing the orchestrator parsed.** `plan-reviewer`
  wrote `CHANGES REQUESTED` (with a space) in its output format while `/orchestrate` branched on
  `"CHANGES_REQUESTED"`, so the agent was told two spellings in one turn and a rejected plan
  could be read as an unparseable block. The underscore form is now the only one, in the
  frontmatter description, the markdown heading, and the rules.
- **`/orchestrate` referred to a stage that does not exist.** The verify-passed branch sent the
  orchestrator to a "Stage 3 of 3 (mark Completed)" that does not exist, while Stage 3 is
  Implement; it now points at
  the **Mark Completed** step by name.
- **The verify spawn asked for an effort level the `Agent` tool cannot set.** "sonnet, low
  effort" is now just "sonnet" — the model is settable, the effort is not.

### Changed
- **The JSON contracts moved into the agent definitions.** `/orchestrate` already required that
  anything durable about an agent's behavior live in its definition rather than in a spawn
  prompt that is re-paid every time — but the planner's context pack / risk profile, the
  reviewer's verdict, and the coding agent's summary contracts existed *only* in the command,
  and none of those three agent files mentioned it had to emit JSON at all. Each contract now
  lives in its agent definition (with per-field guidance the command had no room for), and the
  command names the fields it parses instead of restating the shape. `verify` already did this.
- **A component may use a generic, side-effect-free hook.** `clean-fullstack-architecture`
  forbade `components/` from importing `hooks/` outright, which `react-clean` Rule 3 appeared to
  contradict — its example component consumes a TanStack Query hook — leaving the coding agent
  holding two skills that disagreed. The rule now turns on what a hook *brings in*: a media
  query, a debounce, or a focus trap is a UI utility and is allowed; any feature hook, any hook
  wrapping `useQuery`/`useMutation` or a service, and any hook with an outside side effect stay
  forbidden. Both skills also now say plainly that a component consuming a query hook is a
  **container** in the layer taxonomy — the two skills draw the naming line differently and
  agree on the substance.
- **`server/` is a declared feature layer.** The worked `socials/` example used
  `common/server/`, but the per-feature structure list and the validation checklist never
  mentioned it. It is now listed with its boundary — never imported from a component,
  container, or hook — and cross-referenced to `clean-tanstack-start`, which carries the same
  boundary as file suffixes.

### Removed
- **`.github/copilot-instructions.md`.** It described a `skills/<name>/` layout the repository
  stopped using when it became a plugin marketplace, and knew nothing about `agents/`,
  `commands/`, or the manifests — so it pointed anyone following it at the wrong directory.
- **`ai-planning-workflow/references/feedback-templates.md`.** Every template in it was already
  inline in `SKILL.md` at the phase that uses it, verbatim, including the response-patterns
  table. Two copies of the same text drift; the inline ones are the copies that get read.

## [0.20.0] - 2026-07-30

### Added
- **`ts-clean` Rule 4 — configuration in `.config.ts`, environment variables validated.**
  Nothing said where configuration was allowed to live, so per-environment values ended up
  inline at their use site and `process.env` was read from services, components, and route
  handlers alike — usually as `process.env.API_KEY!` or `process.env.PORT ?? ''`, which turns
  a missing variable into an `undefined` that surfaces hours later as a confusing runtime
  failure, or worse, a silent connection to the wrong place. The rule puts configuration
  values (base URLs, timeouts, limits, flags, credentials) in a `.config.ts` module named
  after what it configures and exporting one frozen object, makes those modules the **only**
  place `process.env` is read, and requires every required variable to be checked at module
  load and throw with its name — so a misconfigured deploy dies at startup instead of on the
  first request that needs the value. Optional variables get an explicit typed default with
  validated coercion (`Number(process.env.PORT)` is `NaN`, `Boolean('false')` is `true`), and
  secrets and connection targets are never defaulted at all. A project-wide schema validator
  (Zod, Valibot) satisfies the rule too — the requirement is failing loudly at startup, not a
  particular helper. Client-imported config may only carry framework-public (`VITE_`,
  `NEXT_PUBLIC_`) variables; secrets stay in a server-only module.

- **`clean-tanstack-start` Rule 3 — configuration split by environment.** `ts-clean` Rule 4
  puts configuration in `.config.ts` modules, which in a Start app is not enough on its own: a
  single config module holding a public base URL beside a Stripe secret is a module a component
  can import, and the secret ships to the browser. Configuration now splits along the same
  boundary as the rest of the app — client-safe values (framework-public `VITE_` vars, public
  URLs, limits, flags) in `*.config.ts`, secrets and internal targets in `*.config.server.ts`,
  which is a `.server.ts` file for every purpose including Rules 1 and 2. The dependency runs
  one way: server config may import client config and spread it; client config may never import
  server config, and no server config value may be re-exported back across the boundary. A
  value a component genuinely needs is by definition not a secret — it goes in the client-safe
  config behind a public-prefixed variable, or the component gets the behavior through a server
  function instead. The old Rules 3–5 renumbered 4–6.

### Changed
- **The coding agent and plan reviewer enforce Rule 4.** The coding agent's `ts-clean` line
  names the config-module and env-validation requirements, and the reviewer's plugin-skill
  check flags a planned `process.env` read outside a `.config.ts`, an unchecked required
  variable, or a defaulted secret as a **major** issue. The coding agent's
  `clean-tanstack-start` line names the client/server config split alongside the existing file
  categories.
- **The plan reviewer now checks plans against `clean-tanstack-start`.** Its plugin-skill
  checklist listed `clean-fullstack-architecture`, `ts-clean`, and `react-clean` but never the
  Start skill, so the coding agent was held to rules the reviewer never read — a plan could
  direct a `.server.ts` import from a component, an `await import()` of a server function, or a
  secret in a client-importable config and pass review. The skill is now in the list with its
  file split, config split, static-import, per-handler auth, and cache-header rules, and a
  secret in a client-importable config joins the examples of a **major** issue.

## [0.19.0] - 2026-07-28

### Added
- **`clean-tanstack-start` skill.** `ts-clean` governs how a TypeScript module is shaped, but
  nothing encoded where TanStack Start *server* code is allowed to live — so server functions
  ended up beside components, DB clients sat in unsuffixed modules a client file could import,
  and `ts-clean` Rule 2's code-splitting exception read as license to `await import()` a heavy
  server module. That last one is the dangerous case: a dynamic import hides the module from
  the build's environment shaking, so the handler is never replaced with an RPC stub and its
  server logic can ship to the browser. The skill encodes the framework's three-category file
  split (`.functions.ts` wrappers, `.server.ts` server-only helpers, plain `.ts` client-safe
  code) with a table of who may import what, forbids server-only code in any module a client
  file can reach, and states that server functions are imported statically only — explicitly
  overriding `ts-clean`'s exceptions, since server code is already excluded from the client
  bundle and there is no size to save. Code-split the calling component instead.

  Two safety rules from the same guide come with it, because both failure modes are invisible
  locally. **Every server function is its own auth boundary** — it is an endpoint reachable
  independently of whichever route renders the calling UI, so a route's `beforeLoad` guard is
  route UX, not the data boundary; the rule also separates authorization from authentication,
  since an owner or tenant id arriving in the validated payload is attacker-controlled input.
  And **`Cache-Control: public` is banned on any identity-dependent response** — it tells every
  CDN and proxy the body may be served to anyone, so one user's response gets replayed to the
  next; authenticated responses are `private` with a `Vary: Cookie, Authorization`, sensitive
  ones `no-store`.

  Source: https://tanstack.com/start/v0/docs/framework/react/guide/server-functions#file-organization

### Changed
- **The coding agent loads `clean-tanstack-start`.** Its skill list and its "obey the plugin's
  skills" rule now name the skill alongside `ts-clean` and `react-clean`, triggered by any file
  that defines, imports, or calls a `createServerFn` server function.

## [0.18.0] - 2026-07-26

### Changed
- **The planner sets direction instead of writing the code.** Its old rule — *"add
  `validateEmail(input: string): boolean` to `src/utils/validation.ts`"* is good — pushed
  plans down to the altitude of a diff, which pre-decided naming and structure the coding
  agent's skills are supposed to govern, and made every revision cycle re-litigate code
  nobody had written yet. The plan now opens with a **Direction** section (which module
  carries which responsibility, how data flows, what it mirrors) and lists **work items**
  as *Area / Intent / Direction / Done when* instead of *Files / Action*. Snippets, diffs,
  signatures, and type definitions are banned outright; naming, signatures, and the edits
  themselves belong to the coding agent. The counterweight rule is explicit — direction is
  not vagueness, so every item still names its files, the code to mirror, the API to use,
  and an observable outcome.
- **The planner researches best practices instead of deferring to the interview brief.**
  The old rule told it *not* to re-run research because the brief covered it — but the
  brief stops at the product/architecture altitude, so nothing checked the implementation
  approach against the official docs for the versions the project actually pins. The
  planner now researches the pinned libraries' current idioms and deprecations, the
  established pattern for the kind of work, and the security/a11y/performance practices
  that apply, and reports them in a **Best practices applied** section with sources. This
  happens on the **scout turn**, inside the dead air of the interview, so it costs tokens
  rather than wall-clock.
- **The interviewer must search the web, every time.** Research was step 4 of its process
  but nothing made it mandatory, so a confident-looking brief could be written from memory
  and quietly recommend an approach that was deprecated two versions ago. The step now
  spells out the five things to establish (current approach, library landscape, pitfalls,
  UX conventions, security/privacy/a11y/compliance), demands official docs over blog posts
  and version checks against what the codebase pins, and a new rule states plainly that a
  brief whose *Research findings* cite no external source is incomplete.
- **The reviewer polices altitude and grounding.** Its "Specificity" check asked whether
  signatures were *precise enough* — the exact thing plans no longer carry. It is replaced
  by an **Altitude** check that fires in both directions (dictated code is minor, or major
  when it would force a skill violation; a work item with no files, no approach, or no
  "done when" is major) and a **Best-practice grounding** check that treats an approach
  contradicting the pinned version's docs as major.
- **The coding agent owns the code-level decisions.** It now translates direction into
  code — choosing naming, signatures, and structure under the plugin's skills — and
  "deviating from the plan" is redefined as changing the approach, boundaries, or scope,
  never as picking a name the plan left open.

## [0.17.0] - 2026-07-26

### Added
- **`design-doc` Rule 5 — no tickets, no code references.** Rule 4 restricted which
  documents a design doc may *link* to, but nothing stopped the prose itself from citing a
  ticket or naming the implementation, so drafts came back anchored to `JIRA-1234`, "phase 2",
  and the component and file names of whatever happened to exist. The new rule bans tickets,
  issues, PRs, roadmap items, and milestones alongside file paths, component and function
  names, routes, props, CSS classes, config keys, and code snippets — surfaces and elements
  are named as the user sees them (the **project sidebar**, the **share dialog**), and a fact
  that only makes sense by pointing at a ticket or a file is not a design fact at all. The
  after-drafting checklist gained a matching check.

## [0.16.0] - 2026-07-24

### Added
- **`ts-clean` skill — clean TypeScript for every `.ts`/`.tsx` file.** The generic rules
  were living inside `react-clean`, so they only fired when someone was editing a
  component: a service could hide an `await import()` in a helper and a domain module could
  narrate itself line by line without ever tripping a rule. `ts-clean` now owns them —
  one module per file named after its primary export (`index.ts` stays a barrel), static
  top-of-file imports with the code-splitting / SSR / optional-dependency exceptions spelled
  out, and self-documenting code over comments with explicit keep and delete lists.

### Changed
- **`react-clean` is now the React layer on top of `ts-clean`.** Its old Rule 6 (static
  imports) and Rule 8 (comments) moved to `ts-clean`; the prop-drilling rule renumbered
  7 → 6, and Rule 1 kept only the component-specific part of one-module-per-file. A new
  prerequisite section tells the reader to load `ts-clean` as well, and the finishing
  checklist defers to its checklist instead of duplicating it.
- **The coding agent loads `ts-clean` for any TypeScript file**, not just React ones —
  `react-clean` is now described as stacking on top of it rather than repeating it.
- **The plan reviewer checks plans against the plugin's skills.** It gained the `Skill`
  tool and a new checklist item ("Plugin skill compliance"): it loads
  `clean-fullstack-architecture`, `ts-clean`, and `react-clean` for the code a plan touches,
  and treats a step that would force a violation as a **major** issue. Previously the coding
  agent was held to these rules but nothing checked the plan for steps that made them
  impossible to follow.

## [0.15.0] - 2026-07-23

### Added
- **`react-clean` Rule 8 — let the code explain itself.** The skill said nothing about
  comments, so generated components came back narrated line by line (`// handle the click`,
  `// --- state ---`, commented-out leftovers). The new rule defaults to zero comments and
  makes the fix a rename, a named constant, an extracted hook, a type, or a test — with an
  explicit keep-list for the things code genuinely cannot say: a *why*, a link to a spec or
  ticket, a justified deviation from another rule, a non-local warning, public API docs, and
  `TODO`s with a concrete referent. Added to the completion checklist.

## [0.14.0] - 2026-07-23

Latency pass on `/orchestrate`: the pipeline was serial end to end, and three stages were
redoing work an earlier stage had already done. Same gates, same caps, less wall-clock.

### Changed
- **The planner now scouts in parallel with the interview.** `/orchestrate` spawns
  `implementation-planner` in **scout-only** mode in the *same tool block* as
  `feature-interviewer`: it surveys the codebase and emits the context pack while the
  interview runs and the user answers `AskUserQuestion`, then parks. When the Decisions are
  settled they go to the *same* agent via `SendMessage` and it plans from files it has
  already read. Removes a full cold codebase exploration from the critical path.
- **The reviewer now pre-reads in parallel with the planning.** `plan-reviewer` is spawned
  in **pre-read only** mode as soon as the context pack exists, gated on the scout's
  provisional risk profile, so its mandatory file reading overlaps with the plan being
  written. The real review gate is still applied mechanically to the final risk profile; a
  pre-warmed reviewer that the gate then skips is simply dropped.
- **The coding agent no longer runs the full suite.** It does a *targeted* self-check on
  what it touched; `verify` remains the sole authoritative gate and runs the gating
  commands concurrently. Previously both ran everything — the coding agent sequentially —
  which duplicated the slowest block on the path, twice when a fix cycle happened.
- **Re-verification fails fast.** After a fix, `/orchestrate` hands the previously failing
  commands to the fresh `verify` agent, which runs those first and reports immediately if
  any still fails instead of running the rest of the suite for a result that cannot pass.
- **Normal-risk plan review runs on Sonnet**; the two high-risk lenses stay on Opus.
- **Thinner spawn prompts.** The verify agent's judging and output-hygiene rules and its
  JSON contract, and the coding agent's skill obligations, moved out of the `/orchestrate`
  spawn prompts into the agent definitions, where they are not re-paid on every spawn.

### Added
- **`e2eCommand` in the context pack.** The planner reports the project's e2e command (or
  `"none"`), and `/orchestrate` passes it to every `verify` spawn. When supplied, `verify`
  skips its e2e discovery sweep entirely instead of globbing for `playwright.config.*`,
  `cypress/`, and `e2e/` on every run.
- **Two-turn modes** documented in the `implementation-planner` (scout → plan) and
  `plan-reviewer` (pre-read → review) agent definitions, so both behave correctly whether
  they are spawned early or in the classic one-turn way.

## [0.13.0] - 2026-07-23

### Added
- **`verify` agent runs end-to-end tests when the project has them.** It now discovers an
  e2e suite on its own (scripts matching `e2e`/`cypress`/`playwright`, `playwright.config.*`
  / `cypress.config.*` / `wdio.conf.*` / `.detoxrc*`, `e2e/` and `cypress/e2e/` directories,
  `Makefile`/`tox` e2e targets) and runs it even when the handed-over verification commands
  omit it. A project with no e2e suite is reported as such, not as a failure.
- **E2E-aware run strategy.** Fast checks (unit tests, lint, typecheck, build) still go out
  as one concurrent batch; e2e runs afterwards on its own with the maximum timeout, since
  those suites bind ports, share a database, and drive a browser. The agent lets the
  project's own tooling start the app (Playwright `webServer`, `start-server-and-test`) and
  prefers headless/CI invocations over watch modes.
- **`skipped` verification results.** An e2e suite that cannot run for environment reasons —
  browsers not installed, no display, a missing service or credentials — is reported as
  skipped with the reason rather than as a pass or a code failure. `/orchestrate` carries a
  `skipped` field in the verify JSON contract and requires skipped commands to be named in
  the completion report.

### Changed
- `verify` may re-run a **single** e2e spec once to separate a flake from a real break, and
  must report the retry; whole-suite re-runs remain forbidden. Failure extraction now calls
  for the failing spec plus the assertion or selector, and explicitly bans pasting e2e
  traces.

## [0.12.0] - 2026-07-23

### Added
- **`react-clean` Rule 6 — static imports at the top of the file.** Bans `await import()` /
  in-function `require()` as a default, with a narrow exception list (route- and
  component-level code splitting via `lazy`, a heavy dependency on a rare path, browser-only
  modules under SSR, genuinely optional dependencies). Exceptions must sit at module scope
  and carry a one-line comment explaining why they are dynamic.
- **`react-clean` Rule 7 — no prop drilling.** A prop a component only relays to a child is
  a refactor signal: prefer composition (`children`/slot props), then moving state down or
  the consumer up, then context for truly global values, then a store for server/app-wide
  state. One level of pass-through is fine; two or more with untouched intermediates is not.
  Notes the overlap with the Rule 5 props ceiling — a component with many relayed props
  should be taking `children`.

### Changed
- Extended the `react-clean` skill description and finishing checklist to cover both new
  rules.

## [0.11.0] - 2026-07-13

### Changed
- **`feature-interviewer` agent is now selective about what it escalates.** It surfaces an
  open decision to the user *only* when the choice genuinely needs them: a significant
  architecture decision, a library or framework choice the codebase doesn't already dictate,
  a point of genuinely unclear intent, or a contradiction with `prd.md`/`design.md`. Every
  other choice it resolves itself and records as an assumption. Adds an explicit "what clears
  the bar" filter, a `Type:` tag and "why it needs you" line per decision, and makes
  returning zero open decisions a valid outcome — biasing toward a short, high-stakes brief
  over a long list of choices the user doesn't care about.

## [0.10.0] - 2026-07-13

### Added
- **`prd` skill.** Guides creating or updating a product requirements document — the
  requirements from the user's point of view, kept durable as tickets and implementation
  change underneath. Enforces product-only content (no ticket, code, technology, or
  migration references), cohesive per-product-area descriptions with stable anchor codes
  instead of atomic per-feature checklists, and positive framing of behavior. Prescribes a
  fixed eight-section structure and rules for revising a living PRD in place.
- **`/prd` command.** Loads the `prd` skill and drives it to create or update a product
  requirements document for a given product or feature. Takes the target as an argument and
  prompts for one if omitted.

## [0.9.0] - 2026-07-10

### Fixed
- **The `coding` agent can now actually invoke skills.** Added the `Skill` tool to the
  agent's `tools` list — previously it was told to "invoke the `react-clean` skill" but
  had no `Skill` tool, so the instruction was impossible to follow.

### Changed
- **`coding` agent loads skills up front.** It now invokes the `clean-fullstack-architecture`
  skill before writing any production code and the `react-clean` skill before touching any
  React file, handles namespaced skill names, and invokes each skill once per session rather
  than per file. The `/orchestrate` implement-stage prompt was updated to match.

## [0.8.1] - 2026-07-10

### Changed
- **`/design` command no longer hardcodes `design.md`.** Clarifies that the skill decides
  the filename and whether the design lives in one doc or splits across several
  cross-referenced docs (`design.md` is only the conventional default), and to update an
  existing design doc in place rather than create a duplicate.

## [0.8.0] - 2026-07-10

### Added
- **`/design` command.** Loads the `design-doc` skill and drives it to create or update a
  design doc for a given screen, surface, or flow. Takes the target as an argument and
  prompts for one if omitted.

## [0.7.0] - 2026-07-10

### Added
- **`design-doc` skill.** Guides creating a design doc (`design.md`) that specifies how a
  product looks and behaves — the intended end state, not how to build it. Enforces four
  core rules (target-state not procedure, structural altitude not pixel-level, no changelog,
  split by concern with cross-references), a standard document shape, a per-surface
  layout → content → states → responsive pattern, and style rules favoring ASCII layout
  diagrams and state tables.

## [0.6.0] - 2026-07-10

### Added
- **`react-clean` skill — Rule 5 "Keep components and their props small."** Adds hard size
  ceilings that trigger a refactor: ≤ 150 lines per component file, ≤ 50 lines of returned
  JSX, ≤ 3 levels of JSX nesting, and one reason to render. Adds props limits: ≤ 5 props,
  with an ordered remediation (composition via `children`/slots → group related props into
  one object → split the component) and a ban on boolean-flag soup in favor of a single
  `variant` union. Cohesive inputs (a typed props object, `children`, event handlers) are
  explicitly exempt from the props budget.
- Two matching checklist items and an updated skill `description` covering the new limits.

## [0.5.0] - 2026-07-09

### Changed
- **`/orchestrate` core is now persistent-agent, main-loop driven.** The plan → review →
  revise → implement → verify pipeline no longer runs as a background `Workflow` script;
  it runs in the main loop with the planner, plan-reviewer, and coding agents each spawned
  **once** via `Agent` and resumed across revision/fix cycles via `SendMessage`. Their
  context (the plan, the files they read, prior reasoning) now survives each cycle instead
  of being re-sent, cutting the token/latency cost of the revision and fix loops. `verify`
  is still spawned fresh each run (cheap Sonnet; a clean re-run is desired).
- Because there is no schema enforcement in the main loop, each core agent now ends its
  reply with a single fenced `json` block (context pack + risk profile, review verdict,
  implementation summary, verify results) that the orchestrator parses to drive control
  flow. The deterministic gates are preserved as explicit, mechanical rules: the review-skip
  gate (≤2 files, no dep, no API, criteria auto-checkable), the high-risk parallel-lens test
  (new API/dep or >5 files), the single revision cap, and the single fix cap are unchanged.

### Removed
- Deleted `workflows/orchestrate-core.js` and the `workflows/` directory. The deterministic
  workflow is fully replaced by the persistent-agent main-loop pipeline above.

## [0.4.2] - 2026-07-08

### Changed
- Agent invocations now use plugin-namespaced `subagent_type` names. `orchestrate-core`
  spawns `clean-architecture:{implementation-planner,plan-reviewer,coding,verify}`, and the
  `/orchestrate` command spawns `clean-architecture:feature-interviewer`. This prevents
  collisions with same-named agents from other plugins or the host project now that both
  bare and namespaced names are registered.

### Removed
- Dropped the stale `feature-interviewer` agent reference from the `ai-planning-workflow`
  skill's interview phase.

## [0.4.1] - 2026-07-08

### Fixed
- `orchestrate-core` now parses `args` when it arrives as a JSON string, not just as an
  object. Previously a string-typed payload made `args.task` undefined, so the planner
  received an untitled task with no criteria and no interview context.
- `orchestrate-core` Verify stage is now baseline-aware and output-hygienic. It judges
  pass/fail by whether the change *introduced* failures rather than by absolute exit codes
  (a command non-zero only due to a known pre-existing baseline, e.g. `tsc -b`, counts as a
  pass at/below baseline), gates only on the project's named gating commands, and caps each
  result's output to a few lines with a single StructuredOutput call — preventing the
  oversized-output fail loop that could exhaust the retry cap and crash the workflow.

## [0.4.0] - 2026-07-08

### Added
- `verify` agent: a lightweight, run-only verification agent (Bash-focused, no code edits)
  on a cheaper model. The `orchestrate-core` Verify stage now uses it instead of the full
  `coding` agent.

### Changed
- **Model & effort tiering** in `orchestrate-core`: planning runs on Opus at high effort;
  review, revision, implementation, and the fix loop stay on Opus; verification runs on
  Sonnet at low effort. This cuts cost on the loop-prone verify stage without touching
  reasoning-heavy stages.
- **Risk-scaled review**: when the review gate requires a review, high-risk plans (new
  public API, new dependency, or >5 files touched) now get two parallel reviewers with
  distinct lenses (correctness vs. codebase-fit), merged into one verdict; normal-risk plans
  keep the single holistic reviewer. Same wall-clock, broader coverage where risk is highest.

## [0.3.0] - 2026-07-08

### Added
- Deterministic `orchestrate-core` workflow (`workflows/orchestrate-core.js`): a
  code-controlled plan → gated review → single revision → implement → verify (with a
  fix-and-recheck loop) pipeline that returns a structured `completed`/`escalate`/`aborted`
  result.

### Changed
- `/orchestrate` is now a **hybrid**: the interactive shell (task selection, approval, and
  the interview decisions) runs in the main loop, then hands the mechanical core off to the
  `orchestrate-core` workflow. The review skip gate and the verify/fix loop are now
  deterministic code rather than model judgment.

## [0.2.0] - 2026-07-08

### Added
- `feature-interviewer` agent and an interview/challenge stage before planning, so
  non-trivial features settle their open decisions with the user before a plan is written.
- `/orchestrate` command: picks the next actionable roadmap task and drives it through
  interview → plan → review → implement.
- `react-clean` skill: rules for clean React components (one component per file, at most one
  `useEffect`, no data-layer access from components).

## [0.1.0] - 2026-07-07

### Added
- Initial packaging as a Claude Code plugin.
- `clean-fullstack-architecture` skill with hexagonal dependency rules.
- `ai-planning-workflow` skill.
- `implementation-planner`, `plan-reviewer`, and `coding` agents.

[0.5.0]: https://github.com/husdeli/skills/releases/tag/v0.5.0
[0.4.1]: https://github.com/husdeli/skills/releases/tag/v0.4.1
[0.4.0]: https://github.com/husdeli/skills/releases/tag/v0.4.0
[0.3.0]: https://github.com/husdeli/skills/releases/tag/v0.3.0
[0.2.0]: https://github.com/husdeli/skills/releases/tag/v0.2.0
[0.1.0]: https://github.com/husdeli/skills/releases/tag/v0.1.0
