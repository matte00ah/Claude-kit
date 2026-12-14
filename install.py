"""Install or update the Claude kit in a project.

Copies the agents, skills, hooks and scripts into the project's .claude/ folder, merges the
kit hooks and permission rules into .claude/settings.json, writes the kit instructions into a marked block of
CLAUDE.md and creates CLAUDE.project.md if missing. Content written by the user is never
overwritten, so the script can be re-run at any time to update a project to the latest kit.

Usage:
    python install.py <project_dir>
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent
KIT_CLAUDE_DIR = KIT_DIR / "claude"
BLOCK_START = "<!-- claude-kit:start (managed by install.py, do not edit inside this block) -->"
BLOCK_END = "<!-- claude-kit:end -->"
SKIPPED_NAMES = {"__pycache__", "settings.json"}


class InstallError(Exception):
    """Raised when the kit cannot be installed safely."""


def copy_kit_files(target_claude_dir: Path) -> list[str]:
    """Copy the kit's .claude files into the project, overwriting only kit-owned files.

    Returns:
        The project-relative paths of the copied files.
    """
    copied = []
    for source in sorted(KIT_CLAUDE_DIR.rglob("*")):
        relative = source.relative_to(KIT_CLAUDE_DIR)
        if source.is_dir() or SKIPPED_NAMES.intersection(relative.parts):
            continue
        destination = target_claude_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        copied.append((Path(".claude") / relative).as_posix())
    return copied


def _merge_hooks(kit_hooks: dict, project_hooks: dict) -> dict:
    """Add each kit hook to its event, unless a hook with the same command is already there."""
    hooks = dict(project_hooks)
    for event, kit_entries in kit_hooks.items():
        entries = list(hooks.get(event, []))
        known = {hook.get("command") for entry in entries for hook in entry.get("hooks", [])}
        for kit_entry in kit_entries:
            commands = {hook.get("command") for hook in kit_entry.get("hooks", [])}
            if not commands <= known:
                entries.append(kit_entry)
        hooks[event] = entries
    return hooks


def _merge_permissions(kit_permissions: dict, project_permissions: dict) -> dict:
    """Add the kit permission rules (e.g. denied git commands) to the project's, without duplicates."""
    permissions = dict(project_permissions)
    for kind, kit_rules in kit_permissions.items():
        rules = list(permissions.get(kind, []))
        rules += [rule for rule in kit_rules if rule not in rules]
        permissions[kind] = rules
    return permissions


def merge_settings(kit_settings: dict, project_settings: dict) -> dict:
    """Add the kit hooks and permission rules to the project settings, keeping everything already there."""
    merged = dict(project_settings)
    merged["hooks"] = _merge_hooks(kit_settings.get("hooks", {}), merged.get("hooks", {}))
    merged["permissions"] = _merge_permissions(
        kit_settings.get("permissions", {}), merged.get("permissions", {})
    )
    return merged


def install_settings(settings_path: Path) -> str:
    """Merge the kit hooks into the project's settings.json, creating it if missing."""
    kit_settings = json.loads((KIT_CLAUDE_DIR / "settings.json").read_text(encoding="utf-8"))
    project_settings = {}
    if settings_path.is_file():
        try:
            project_settings = json.loads(settings_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise InstallError(f"{settings_path} is not valid JSON ({error}); fix it and re-run.") from error
    merged = merge_settings(kit_settings, project_settings)
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return "updated" if project_settings else "created"


def upsert_kit_block(existing: str, kit_instructions: str) -> str:
    """Return CLAUDE.md content with the kit block replaced, or inserted at the top if absent."""
    block = f"{BLOCK_START}\n{kit_instructions.strip()}\n{BLOCK_END}\n"
    if BLOCK_START in existing and BLOCK_END in existing:
        before, rest = existing.split(BLOCK_START, 1)
        after = rest.split(BLOCK_END, 1)[1].lstrip("\n")
        return before + block + (f"\n{after}" if after else "")
    if not existing.strip():
        return block
    return f"{block}\n{existing}"


def install_claude_md(claude_md_path: Path) -> str:
    """Write the kit instructions into the project's CLAUDE.md, keeping the user's own content."""
    kit_instructions = (KIT_DIR / "CLAUDE.md").read_text(encoding="utf-8")
    existed = claude_md_path.is_file()
    existing = claude_md_path.read_text(encoding="utf-8") if existed else ""
    claude_md_path.write_text(upsert_kit_block(existing, kit_instructions), encoding="utf-8")
    return "updated" if existed else "created"


def install_project_file(project_md_path: Path) -> str:
    """Create CLAUDE.project.md from the kit template, only if the project does not have one."""
    if project_md_path.is_file():
        return "kept (already present)"
    shutil.copy2(KIT_DIR / "CLAUDE.project.md", project_md_path)
    return "created"


def install(project_dir: Path) -> list[str]:
    """Install or update the kit in `project_dir` and return a report line for each item."""
    if not project_dir.is_dir():
        raise InstallError(f"project folder not found: {project_dir}")
    if project_dir.resolve() == KIT_DIR:
        raise InstallError("the target is the kit itself: pass the path of a project folder.")
    # Settings first: if the project's settings.json is invalid, nothing has been copied yet.
    settings_status = install_settings(project_dir / ".claude" / "settings.json")
    copied = copy_kit_files(project_dir / ".claude")
    return [
        f".claude/ files copied: {len(copied)}",
        f".claude/settings.json: {settings_status}",
        f"CLAUDE.md: {install_claude_md(project_dir / 'CLAUDE.md')}",
        f"CLAUDE.project.md: {install_project_file(project_dir / 'CLAUDE.project.md')}",
    ]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Install or update the Claude kit in a project.")
    parser.add_argument("project_dir", type=Path, help="root folder of the project")
    args = parser.parse_args()
    try:
        report = install(args.project_dir)
    except InstallError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Claude kit installed in {args.project_dir.resolve()}")
    for line in report:
        print(f"  - {line}")
    print("Open the project with Claude Code: the first session will check the graphify setup.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
