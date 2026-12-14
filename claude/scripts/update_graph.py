"""Stop / SubagentStop hook: incrementally update the graphify graph after file changes.

Runs when the main agent finishes a response and when a subagent (e.g. developer,
test-writer) finishes. If graphify is available (the command recorded in CLAUDE.project.md,
or `graphify` on the PATH), the graph exists and source files changed
since its last update, it runs `graphify update .`. It never blocks Claude: it always exits 0.
The outcome of the last run is written to .claude/tmp/graph_update.log.
"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime

sys.dont_write_bytecode = True  # keep the project's .claude/scripts free of __pycache__

from graph_common import ROOT, UPDATE_MARKER, changed_since, graph_reference_time, graphify_command

UPDATE_TIMEOUT_S = 280  # stays below the hook timeout set in settings.json
LOG_FILE = ROOT / ".claude" / "tmp" / "graph_update.log"


def _log(message: str) -> None:
    """Record the outcome of the last run, for troubleshooting."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}\n", encoding="utf-8")


def _run_update(command: list[str], changed: int) -> None:
    """Run the incremental update and record its outcome."""
    try:
        result = subprocess.run(
            [*command, "update", "."], cwd=ROOT, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=UPDATE_TIMEOUT_S,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        _log(f"update failed: {error}")
        return
    if result.returncode != 0:
        _log(f"update failed (exit {result.returncode}): {result.stderr.strip()[-500:]}")
        return
    UPDATE_MARKER.parent.mkdir(parents=True, exist_ok=True)
    UPDATE_MARKER.touch()
    _log(f"graph updated ({changed} changed source files)")


def main() -> int:
    sys.stdin.read()  # hook payload: not needed, but consumed so the caller is never blocked
    command = graphify_command()
    reference = graph_reference_time()
    if command is None or reference is None:
        return 0
    changed = changed_since(reference)
    if changed:
        _run_update(command, len(changed))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # a hook must never break the session
        _log(f"unexpected error: {error}")
        sys.exit(0)
