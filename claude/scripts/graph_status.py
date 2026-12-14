"""Summarise the status of the project's graphify graph in a few lines.

Run it at the start of every session (see .claude/CLAUDE.md). It prints the graph status, the
recommended action and, when the graph must be built from scratch, who should build it
(the main agent or the graph-builder subagent), without the agent reading any file.

Usage:
    python .claude/scripts/graph_status.py
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True  # keep the project's .claude/scripts free of __pycache__

from graph_common import ROOT, changed_since, graph_reference_time, is_git_repo, source_files

REBUILD_RATIO = 0.5        # above this share of changed files a full rebuild is preferable
STALE_DAYS = 5             # non-git projects: beyond this gap the user is asked
LARGE_TREE_FILES = 300     # more source files than this: build with the subagent
LARGE_TREE_DIRS = 40       # more folders containing source files than this: build with the subagent
LARGE_TOTAL_LINES = 30_000  # few but massive files: build with the subagent


def _count_lines(relative_path: Path) -> int:
    """Count the lines of a file without decoding it (0 for unreadable or binary documents)."""
    try:
        with open(ROOT / relative_path, "rb") as handle:
            return sum(chunk.count(b"\n") for chunk in iter(lambda: handle.read(1 << 20), b""))
    except OSError:
        return 0


def _print_builder() -> None:
    """Measure the project and print which agent should build the graph."""
    files = source_files()
    folders = {path.parent for path in files}
    lines = sum(_count_lines(path) for path in files if path.suffix.lower() not in {".pdf", ".docx"})
    print(f"size: {len(files)} source files in {len(folders)} folders, {lines:,} lines")
    is_large = (
        len(files) > LARGE_TREE_FILES or len(folders) > LARGE_TREE_DIRS or lines > LARGE_TOTAL_LINES
    )
    print(f"builder: {'subagent' if is_large else 'main'}")


def _action_for_existing_graph(reference: datetime) -> str:
    """Choose the action for a project whose graph already exists."""
    if is_git_repo():
        changed = len(changed_since(reference))
        total = max(len(source_files()), 1)
        print(f"repo: git | source files changed since the graph: {changed} of {total} ({changed / total:.0%})")
        if changed == 0:
            return "none"
        return "rebuild" if changed / total > REBUILD_RATIO else "update"
    times = [(ROOT / path).stat().st_mtime for path in source_files()]
    newest = datetime.fromtimestamp(max(times)) if times else None
    gap_days = (newest - reference).total_seconds() / 86400 if newest else 0.0
    newest_text = f"{newest:%Y-%m-%d %H:%M}" if newest else "n/a"
    print(f"repo: no | latest source change: {newest_text} | gap: {max(gap_days, 0):.1f} days")
    return "ask-update" if gap_days > STALE_DAYS else "none"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    reference = graph_reference_time()
    if reference is None:
        print("graph: missing\naction: build")
        _print_builder()
        return 0

    print(f"graph: present (updated {reference:%Y-%m-%d %H:%M})")
    action = _action_for_existing_graph(reference)
    print(f"action: {action}")
    if action == "rebuild":
        _print_builder()
    return 0


if __name__ == "__main__":
    sys.exit(main())
