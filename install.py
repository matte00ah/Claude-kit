"""Install or update the Claude kit in a project.

Everything goes into the project's .claude/ folder, keeping the project root clean. The script can
be re-run at any time to update a project to the latest kit: only what belongs to the kit changes,
and everything written for the project is kept.

What it does:
- copies the kit's agents, skills, hooks and scripts into .claude/, and removes the kit files that
  newer kit versions no longer ship (only files the kit itself installed);
- merges the kit hooks and permission rules into .claude/settings.json, keeping the project's own
  entries, and drops the kit entries that the new kit no longer has;
- writes the kit instructions into a marked block of .claude/CLAUDE.md, keeping the rest of the file;
- creates .claude/CLAUDE.project.md if missing; if present, it keeps every value and only adds the
  sections and fields that newer kit versions introduced;
- moves files left in the project root by older kit versions into .claude/.

Never touched: PLAN.md, CHANGELOG.md, tests, code, data, results, graphify-out/ and the files of an
interrupted chain in .claude/tmp/.

Kit files edited by hand in the project are overwritten by the update, but a copy of the edited
version is saved first in .claude/kit-backup/<date-time>/ and listed in the report.

What the kit installed is recorded in .claude/.kit-manifest.json, used by the next update.

Usage:
    python install.py <project_dir>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent
KIT_CLAUDE_DIR = KIT_DIR / "claude"
BLOCK_START = "<!-- claude-kit:start (managed by install.py, do not edit inside this block) -->"
BLOCK_END = "<!-- claude-kit:end -->"
MANIFEST_NAME = ".kit-manifest.json"
BACKUP_DIR_NAME = "kit-backup"
# Installed by dedicated functions, which preserve the user's content, instead of being copied.
SKIPPED_NAMES = {"__pycache__", "settings.json", "CLAUDE.md", "CLAUDE.project.md"}
# Kit files shipped by versions older than the manifest and no longer part of the kit.
# Paths relative to .claude/; a folder removes everything inside it.
LEGACY_KIT_PATHS = [
    "skills/write-spec",
    # removed when the kit moved to a single-agent workflow (no implement-step chain);
    # the test-locking hooks were kept and are still shipped in claude/hooks/
    "skills/implement-step",
    "agents/developer.md",
    "agents/test-writer.md",
]
# Hook scripts of older kits: settings.json hook commands that run them are removed on update.
LEGACY_HOOK_SCRIPTS: list[str] = []

SECTION_RE = re.compile(r"^## ")
FIELD_RE = re.compile(r"^- ([^:<]+):")


class InstallError(Exception):
    """Raised when the kit cannot be installed safely."""


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------- manifest


def read_manifest(claude_dir: Path) -> dict:
    """Return what the previous install recorded, or an empty manifest for older installs."""
    path = claude_dir / MANIFEST_NAME
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            pass
    return {}


def write_manifest(claude_dir: Path, files: dict[str, str], kit_settings: dict) -> None:
    hooks = sorted(
        {hook.get("command") for entries in kit_settings.get("hooks", {}).values()
         for entry in entries for hook in entry.get("hooks", []) if hook.get("command")}
    )
    manifest = {
        "installed": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "files": files,
        "hook_commands": hooks,
        "permissions": kit_settings.get("permissions", {}),
    }
    (claude_dir / MANIFEST_NAME).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------- kit files


def kit_files() -> list[Path]:
    """The kit files copied as they are, relative to the kit's claude/ folder."""
    return [
        source.relative_to(KIT_CLAUDE_DIR)
        for source in sorted(KIT_CLAUDE_DIR.rglob("*"))
        if source.is_file() and not SKIPPED_NAMES.intersection(source.relative_to(KIT_CLAUDE_DIR).parts)
    ]


def copy_kit_files(claude_dir: Path, manifest: dict, backup_dir: Path) -> tuple[dict[str, str], list[str], list[str]]:
    """Copy the kit files, backing up the ones edited by hand since the last install.

    Returns:
        The installed files with their hashes, the files that changed, and the backed-up files.
    """
    previous = manifest.get("files", {})
    installed, changed, backed_up = {}, [], []
    for relative in kit_files():
        key = relative.as_posix()
        source, destination = KIT_CLAUDE_DIR / relative, claude_dir / relative
        new_hash = _sha256(source)
        if destination.is_file():
            current_hash = _sha256(destination)
            if current_hash == new_hash:
                installed[key] = new_hash
                continue
            # edited since the last install, or a file of the user's with a kit name; installs older
            # than the manifest cannot tell edits apart, so their kit files are simply updated
            if previous and previous.get(key) != current_hash:
                backup = backup_dir / relative
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, backup)
                backed_up.append(key)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        installed[key] = new_hash
        changed.append(key)
    return installed, changed, backed_up


def remove_obsolete_files(claude_dir: Path, manifest: dict, installed: dict[str, str], backup_dir: Path) -> list[str]:
    """Remove the files a previous kit installed that the new kit no longer ships.

    A removed file that had been edited by hand is saved in the backup folder first.
    """
    previous = manifest.get("files", {})
    candidates = {key for key in previous if key not in installed}
    for legacy in LEGACY_KIT_PATHS:
        target = claude_dir / legacy
        if target.is_dir():
            candidates |= {p.relative_to(claude_dir).as_posix() for p in target.rglob("*") if p.is_file()}
        elif target.is_file():
            candidates.add(legacy)
    candidates -= set(installed)  # never remove what the kit being installed ships
    removed = []
    for key in sorted(candidates):
        path = claude_dir / key
        if not path.is_file():
            continue
        if key not in previous or previous[key] != _sha256(path):
            backup = backup_dir / key
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, backup)
        path.unlink()
        removed.append(key)
        parent = path.parent
        while parent != claude_dir and parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent
    return removed


# ---------------------------------------------------------------------------- settings.json


def _merge_hooks(kit_hooks: dict, project_hooks: dict, obsolete: set[str]) -> dict:
    """Drop obsolete kit hooks, then add each kit hook unless its command is already there."""
    hooks = {}
    for event, entries in project_hooks.items():
        kept = []
        for entry in entries:
            entry_hooks = [h for h in entry.get("hooks", []) if h.get("command") not in obsolete]
            if entry_hooks or not entry.get("hooks"):
                kept.append({**entry, "hooks": entry_hooks} if "hooks" in entry else entry)
        if kept:
            hooks[event] = kept
    for event, kit_entries in kit_hooks.items():
        entries = list(hooks.get(event, []))
        known = {hook.get("command") for entry in entries for hook in entry.get("hooks", [])}
        for kit_entry in kit_entries:
            commands = {hook.get("command") for hook in kit_entry.get("hooks", [])}
            if not commands <= known:
                entries.append(kit_entry)
        hooks[event] = entries
    return hooks


def _merge_permissions(kit_permissions: dict, project_permissions: dict, obsolete: dict) -> dict:
    """Drop obsolete kit rules, then add the kit rules without duplicates."""
    permissions = {}
    for kind, rules in project_permissions.items():
        dropped = set(obsolete.get(kind, [])) - set(kit_permissions.get(kind, []))
        permissions[kind] = [rule for rule in rules if rule not in dropped] if isinstance(rules, list) else rules
    for kind, kit_rules in kit_permissions.items():
        rules = list(permissions.get(kind, []))
        rules += [rule for rule in kit_rules if rule not in rules]
        permissions[kind] = rules
    return permissions


def merge_settings(kit_settings: dict, project_settings: dict, manifest: dict | None = None) -> dict:
    """Add the kit hooks and permission rules to the project settings, keeping the project's own.

    Kit entries recorded by the previous install and absent from the new kit are removed.
    """
    manifest = manifest or {}
    kit_commands = {
        hook.get("command") for entries in kit_settings.get("hooks", {}).values()
        for entry in entries for hook in entry.get("hooks", [])
    }
    obsolete_commands = set(manifest.get("hook_commands", [])) - kit_commands
    obsolete_commands |= {
        hook.get("command") for entries in project_settings.get("hooks", {}).values()
        for entry in entries for hook in entry.get("hooks", [])
        if any(f".claude/hooks/{name}" in (hook.get("command") or "") for name in LEGACY_HOOK_SCRIPTS)
    } - kit_commands
    merged = dict(project_settings)
    merged["hooks"] = _merge_hooks(kit_settings.get("hooks", {}), merged.get("hooks", {}), obsolete_commands)
    merged["permissions"] = _merge_permissions(
        kit_settings.get("permissions", {}), merged.get("permissions", {}), manifest.get("permissions", {})
    )
    return merged


def load_project_settings(settings_path: Path) -> dict:
    if not settings_path.is_file():
        return {}
    try:
        return json.loads(settings_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise InstallError(f"{settings_path} is not valid JSON ({error}); fix it and re-run.") from error


def install_settings(settings_path: Path, kit_settings: dict, project_settings: dict, manifest: dict) -> str:
    merged = merge_settings(kit_settings, project_settings, manifest)
    if merged == project_settings:
        return "unchanged"
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return "updated" if project_settings else "created"


# ---------------------------------------------------------------------------- CLAUDE.md


def _split_kit_block(text: str) -> tuple[str, str] | None:
    """Return the text before and after the kit block, or None if the text has no kit block."""
    if BLOCK_START not in text or BLOCK_END not in text:
        return None
    before, rest = text.split(BLOCK_START, 1)
    return before, rest.split(BLOCK_END, 1)[1].lstrip("\n")


def upsert_kit_block(existing: str, kit_instructions: str) -> str:
    """Return CLAUDE.md content with the kit block replaced, or inserted at the top if absent."""
    block = f"{BLOCK_START}\n{kit_instructions.strip()}\n{BLOCK_END}\n"
    parts = _split_kit_block(existing)
    if parts is not None:
        before, after = parts
        return before + block + (f"\n{after}" if after else "")
    return f"{block}\n{existing}" if existing.strip() else block


def install_claude_md(claude_md_path: Path) -> str:
    """Write the kit instructions into .claude/CLAUDE.md, keeping the user's own content."""
    kit_instructions = (KIT_CLAUDE_DIR / "CLAUDE.md").read_text(encoding="utf-8")
    existed = claude_md_path.is_file()
    existing = claude_md_path.read_text(encoding="utf-8") if existed else ""
    updated = upsert_kit_block(existing, kit_instructions)
    if updated == existing:
        return "unchanged"
    claude_md_path.parent.mkdir(parents=True, exist_ok=True)
    claude_md_path.write_text(updated, encoding="utf-8")
    return "updated" if existed else "created"


# ---------------------------------------------------------------------------- CLAUDE.project.md


def _section_key(heading: str) -> str:
    """'## 9. Tools (managed by Claude)' -> 'tools'."""
    text = re.sub(r"^##\s*(\d+\.)?\s*", "", heading.strip())
    return re.sub(r"\s*\(.*\)\s*$", "", text).strip().lower()


def _split_sections(lines: list[str]) -> list[tuple[str | None, list[str]]]:
    """Split a markdown file into (section key, lines); the text before the first section has key None."""
    sections: list[tuple[str | None, list[str]]] = [(None, [])]
    for line in lines:
        if SECTION_RE.match(line):
            sections.append((_section_key(line), [line]))
        else:
            sections[-1][1].append(line)
    return sections


def _fields(lines: list[str]) -> list[tuple[int, str]]:
    """(line index, field name) of the top-level '- Name:' fields outside HTML comments."""
    fields, in_comment = [], False
    for index, line in enumerate(lines):
        if not in_comment and FIELD_RE.match(line):
            fields.append((index, FIELD_RE.match(line).group(1).strip().lower()))
        if "<!--" in line and "-->" not in line.split("<!--")[-1]:
            in_comment = True
        elif in_comment and "-->" in line:
            in_comment = False
    return fields


def merge_project_file(existing: str, template: str) -> tuple[str, list[str]]:
    """Add to an existing CLAUDE.project.md the sections and fields the template has and it lacks.

    Existing values, rows and text are never changed. Returns the new text and what was added.
    """
    project = _split_sections(existing.splitlines())
    added = []
    template_sections = [s for s in _split_sections(template.splitlines()) if s[0] is not None]
    for position, (key, template_lines) in enumerate(template_sections):
        keys = [k for k, _ in project]
        if key not in keys:
            following = [k for k, _ in template_sections[position + 1:]]
            index = next((keys.index(k) for k in following if k in keys), len(project))
            body = list(template_lines)
            if index == len(project) and project[-1][1] and project[-1][1][-1].strip():
                project[-1][1].append("")
            if index < len(project) and (not body or body[-1].strip()):
                body.append("")
            project.insert(index, (key, body))
            added.append(f"section '{template_lines[0].lstrip('# ').strip()}'")
            continue
        section_lines = project[keys.index(key)][1]
        present = {name for _, name in _fields(section_lines)}
        template_fields = _fields(template_lines)
        for order, (t_index, name) in enumerate(template_fields):
            if name in present:
                continue
            anchor = None
            for _, previous_name in reversed(template_fields[:order]):
                matches = [i for i, n in _fields(section_lines) if n == previous_name]
                if matches:
                    anchor = matches[0]
                    break
            if anchor is None:
                existing_fields = _fields(section_lines)
                anchor = existing_fields[-1][0] if existing_fields else 0
            section_lines.insert(anchor + 1, template_lines[t_index])
            present.add(name)
            added.append(f"field '{template_lines[t_index].split(':')[0][2:].strip()}'")
    text = "\n".join(line for _, lines in project for line in lines)
    return (text + "\n" if existing.endswith("\n") or not existing else text), added


def install_project_file(project_md_path: Path) -> str:
    """Create .claude/CLAUDE.project.md from the template, or add to it what newer templates introduced."""
    template = (KIT_CLAUDE_DIR / "CLAUDE.project.md").read_text(encoding="utf-8")
    if not project_md_path.is_file():
        project_md_path.parent.mkdir(parents=True, exist_ok=True)
        project_md_path.write_text(template, encoding="utf-8")
        return "created"
    existing = project_md_path.read_text(encoding="utf-8")
    merged, added = merge_project_file(existing, template)
    if not added:
        return "kept (no new fields)"
    project_md_path.write_text(merged, encoding="utf-8")
    return "kept, added " + ", ".join(added)


# ---------------------------------------------------------------------------- legacy layout


def migrate_legacy_files(project_dir: Path) -> list[str]:
    """Move the files that older kit versions left in the project root into .claude/.

    The user's content is never lost: a filled-in CLAUDE.project.md is moved, and from a root
    CLAUDE.md only the kit block is removed (the file is deleted only if nothing else is left).
    """
    notes = []
    legacy_project = project_dir / "CLAUDE.project.md"
    new_project = project_dir / ".claude" / "CLAUDE.project.md"
    if legacy_project.is_file() and new_project.is_file():
        notes.append("root CLAUDE.project.md left in place: .claude/ already has one, merge them by hand")
    elif legacy_project.is_file():
        new_project.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(legacy_project), str(new_project))
        notes.append("moved CLAUDE.project.md from the project root into .claude/")
    legacy_md = project_dir / "CLAUDE.md"
    parts = _split_kit_block(legacy_md.read_text(encoding="utf-8")) if legacy_md.is_file() else None
    if parts is not None:
        remaining = (parts[0] + parts[1]).strip()
        if remaining:
            legacy_md.write_text(remaining + "\n", encoding="utf-8")
            notes.append("removed the kit block from the root CLAUDE.md (your own rules there are kept)")
        else:
            legacy_md.unlink()
            notes.append("removed the root CLAUDE.md (it only contained the kit block)")
    return notes


# ---------------------------------------------------------------------------- main


def install(project_dir: Path) -> list[str]:
    """Install or update the kit in `project_dir` and return a report line for each item."""
    if not project_dir.is_dir():
        raise InstallError(f"project folder not found: {project_dir}")
    if project_dir.resolve() == KIT_DIR:
        raise InstallError("the target is the kit itself: pass the path of a project folder.")
    claude_dir = project_dir / ".claude"
    first_install = not (claude_dir / "CLAUDE.project.md").is_file() and not (project_dir / "CLAUDE.project.md").is_file()
    settings_path = claude_dir / "settings.json"
    kit_settings = json.loads((KIT_CLAUDE_DIR / "settings.json").read_text(encoding="utf-8"))
    # Validate before changing anything: an invalid settings.json stops the install untouched.
    project_settings = load_project_settings(settings_path)
    manifest = read_manifest(claude_dir)
    backup_dir = claude_dir / BACKUP_DIR_NAME / datetime.now().strftime("%Y-%m-%d_%H%M%S")

    migration_notes = migrate_legacy_files(project_dir)
    installed, changed, backed_up = copy_kit_files(claude_dir, manifest, backup_dir)
    removed = remove_obsolete_files(claude_dir, manifest, installed, backup_dir)
    settings_status = install_settings(settings_path, kit_settings, project_settings, manifest)
    claude_md_status = install_claude_md(claude_dir / "CLAUDE.md")
    project_status = install_project_file(claude_dir / "CLAUDE.project.md")
    write_manifest(claude_dir, installed, kit_settings)

    report = [
        f".claude/ kit files: {len(changed)} added or updated, {len(installed) - len(changed)} unchanged, "
        f"{len(removed)} obsolete removed",
        f".claude/settings.json: {settings_status}",
        f".claude/CLAUDE.md: {claude_md_status}",
        f".claude/CLAUDE.project.md: {project_status}",
        *migration_notes,
    ]
    report += [f"removed obsolete kit file: .claude/{key}" for key in removed]
    if backed_up or any((backup_dir / key).is_file() for key in removed):
        saved = sorted(set(backed_up) | {k for k in removed if (backup_dir / k).is_file()})
        report.append(
            f"copies of kit files that were replaced or removed and may contain your edits are in "
            f"{backup_dir.relative_to(project_dir).as_posix()}/: " + ", ".join(saved)
        )
    if first_install:
        report.append("next: open the project with Claude Code and run /setup-project, then /build-graph")
    return report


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
    return 0


if __name__ == "__main__":
    sys.exit(main())
