---
name: review
description: "Reviews existing code (the working tree, a branch, a ticket, or files) with the code-reviewer agent; the coding agent applies every issue, or none with `report`. Use when the user asks for a code review."
---

# Review

Review the requested code with the shared review command.

## Run the command

1. Resolve `../../commands/review.md` from this skill directory.
2. Read the command file completely before you create a subagent.
3. Replace `$ARGUMENTS` with the request text that follows the skill invocation.
4. Read the skills the command names from the plugin's `skills/<name>/SKILL.md` — `agent-pipeline` before you create the subagent, `technical-writing` for the report, and `sdlc-structure` with `ticket-board` when the target is a ticket. Then create the code-reviewer subagent with the subagent tool of the current runtime.

Treat the shared command as the source of truth for target selection, the spawn prompt, the fix loop, and the report.

In a Codex session, also read [the Codex subagent protocol](../orchestrate/references/codex-subagents.md) before you create the subagent. It names the Codex tool calls and runtime terms that stand in for the Claude ones. It changes nothing about what the code reviewer is asked to do.

Do not invoke a nested `/review` command. Execute the shared instructions directly.

## The fix runs by default

Invoking this skill authorizes the review and the fix. Create the coding subagent when the review raised an issue, unless the invocation ends with `report` or one of the shared command's other Stage 4 exceptions holds.
