"""The plugin's documents agree with each other: names resolve, links resolve, triggers differ, and the Codex copies match.

These check the markdown the agents read, which is where a stale reference or two identical
trigger descriptions do their damage. They run on the files as they stand; nothing is generated.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import PLUGIN, SCRIPTS

COMMANDS = PLUGIN / "commands"
SKILLS = PLUGIN / "skills"
AGENTS = PLUGIN / "agents"
CODEX = PLUGIN / "codex-skills"

SDLC_REF = re.compile(r"\bsdlc:([a-z][a-z0-9-]*)")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
BOARD_CALL = re.compile(r"\bboard\.py\"?[ ]([a-z][a-z-]*)(?=`| -| <|$)|\"\$board\" ([a-z][a-z-]*)", re.M)


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text()
    if not text.startswith("---\n"):
        return {}
    block = text.split("\n---", 1)[0].splitlines()[1:]
    fields: dict[str, str] = {}
    for line in block:
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def without_fences(text: str) -> str:
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            out.append(line)
    return "\n".join(out)


def live_links(text: str) -> list[str]:
    """Links a reader follows from this document: not in a code block, a table row (a destination example), or inline code."""
    prose = []
    for line in without_fences(text).splitlines():
        if line.lstrip().startswith("|"):
            continue
        prose.append(re.sub(r"`[^`]*`", "", line))
    return MD_LINK.findall("\n".join(prose))


def claude_documents() -> list[Path]:
    return (
        sorted(COMMANDS.glob("*.md"))
        + sorted(SKILLS.glob("*/SKILL.md"))
        + sorted(SKILLS.glob("*/references/*.md"))
        + sorted(AGENTS.glob("*.md"))
    )


def source_names() -> dict[str, Path]:
    names: dict[str, Path] = {}
    for path in COMMANDS.glob("*.md"):
        names[path.stem] = path
    for path in SKILLS.glob("*/SKILL.md"):
        names[path.parent.name] = path
    for path in AGENTS.glob("*.md"):
        names[path.stem] = path
    return names


def test_every_sdlc_reference_names_a_real_skill_command_or_agent():
    known = set(source_names())
    missing = {}
    for doc in claude_documents():
        for name in SDLC_REF.findall(doc.read_text()):
            if name not in known:
                missing.setdefault(name, []).append(doc.relative_to(PLUGIN).as_posix())
    assert not missing, f"sdlc: references to nothing: {missing}"


def test_relative_links_resolve():
    broken = []
    for doc in claude_documents():
        for target in live_links(doc.read_text()):
            if target.startswith(("http", "#", "mailto:")) or "<" in target:
                continue
            path = target.split("#", 1)[0]
            if not path:
                continue
            if not (doc.parent / path).resolve().exists():
                broken.append(f"{doc.relative_to(PLUGIN).as_posix()} -> {target}")
    assert not broken, "broken links:\n" + "\n".join(broken)


def test_board_subcommands_cited_in_documents_exist():
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "board.py"), "--help"], capture_output=True, text=True, check=True
    )
    choices = re.search(r"\{([a-z,-]+)\}", result.stdout).group(1).split(",")
    cited = set()
    for doc in claude_documents():
        cited.update(a or b for a, b in BOARD_CALL.findall(doc.read_text()))
    unknown = sorted(cited - set(choices))
    assert not unknown, f"board.py subcommands cited but not defined: {unknown}"


def trigger(description: str) -> str:
    """The `Use when/before/for ...` clause, with case and spacing removed."""
    clause = re.search(r"\bUse (?:when|before|for|to|after|at)\b.*", description)
    return " ".join((clause.group(0) if clause else description).lower().split()).rstrip(".")


def test_no_two_entries_share_a_trigger_clause():
    seen: dict[str, str] = {}
    clashes = []
    for name, path in source_names().items():
        clause = trigger(frontmatter(path).get("description", ""))
        if clause in seen:
            clashes.append(f"{name} and {seen[clause]}")
        seen[clause] = name
    assert not clashes, f"the same trigger clause starts two entries: {clashes}"


def test_descriptions_fit_the_listing_budget():
    over = []
    for path in source_names().values():
        limit = 300 if path.parent == AGENTS else 250
        length = len(frontmatter(path).get("description", ""))
        if not 0 < length <= limit:
            over.append(f"{path.relative_to(PLUGIN).as_posix()}: {length} (limit {limit})")
    assert not over, f"descriptions missing or over the limit: {over}"


def test_exactly_the_side_effect_commands_start_only_when_typed():
    typed = {p.stem for p in COMMANDS.glob("*.md") if frontmatter(p).get("disable-model-invocation") == "true"}
    assert typed == {"run-roadmap", "setup", "orchestrate", "orchestrate-quick", "code", "plan"}


def test_every_skill_stays_under_500_lines():
    long = {p.parent.name: n for p in SKILLS.glob("*/SKILL.md") if (n := len(p.read_text().splitlines())) >= 500}
    assert not long, f"move detail into references/: {long}"


def test_framework_root_folders_are_not_placed_in_the_project():
    wrong = [
        f"{doc.relative_to(PLUGIN).as_posix()}: {m}"
        for doc in claude_documents()
        for m in re.findall(r"<project>/(?:features|designs|diagrams|work)\b", doc.read_text())
    ]
    assert not wrong, f"these folders belong to the framework root: {wrong}"


def test_every_command_declares_its_argument_hint():
    missing = [p.name for p in COMMANDS.glob("*.md") if "argument-hint" not in frontmatter(p)]
    assert not missing, f"commands without argument-hint: {missing}"


@pytest.mark.parametrize("name", sorted(p.parent.name for p in CODEX.glob("*/SKILL.md")))
def test_codex_entry_point_matches_its_source(name):
    codex_path = CODEX / name / "SKILL.md"
    source = source_names().get(name)
    assert source is not None, f"codex entry {name} has no command, skill, or agent of the same name"
    assert frontmatter(codex_path).get("description") == frontmatter(source).get("description"), (
        f"codex-skills/{name} description drifted from {source.relative_to(PLUGIN).as_posix()}"
    )
