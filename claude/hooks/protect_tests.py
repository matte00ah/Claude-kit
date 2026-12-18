"""PreToolUse hook: blocks changes to the approved test files.

If .claude/tmp/tests.lock exists, every Edit/Write/MultiEdit/NotebookEdit on a file
listed in the lock (or on the lock itself) is rejected with exit code 2:
Claude receives the message on stderr and the change is not applied.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / ".claude" / "tmp" / "tests.lock"


def _same_file_key(rel: str) -> str:
    # Windows and macOS are usually case-insensitive about paths:
    # the comparison ignores case so that "Tests/Test_x.py" cannot slip through.
    return rel.casefold()


def main() -> int:
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    if not LOCK.is_file():
        return 0
    try:
        # Read bytes and decode as UTF-8 explicitly: on Windows the default encoding is not UTF-8.
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        return 0

    tool_input = payload.get("tool_input") or {}
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not target:
        return 0

    path = Path(target)
    if not path.is_absolute():
        path = Path(payload.get("cwd") or ROOT) / path
    try:
        rel = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return 0

    try:
        locked = json.loads(LOCK.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        locked = {}

    locked_keys = {_same_file_key(key) for key in locked}
    locked_keys.add(_same_file_key(".claude/tmp/tests.lock"))
    if _same_file_key(rel) in locked_keys:
        print(
            f"Change blocked: '{rel}' is a test file approved by the user. "
            "Tests are locked while the code is written. "
            "If you believe the test is wrong, stop and tell the user (see .claude/CLAUDE.md, section 2.2).",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
