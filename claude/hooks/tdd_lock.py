"""Lock the approved test files while the code is written (see .claude/CLAUDE.md, section 2.2).

Usage (from the project root):
    python .claude/hooks/tdd_lock.py lock <test_file_or_folder> [...]
    python .claude/hooks/tdd_lock.py verify
    python .claude/hooks/tdd_lock.py unlock

`lock` stores the SHA-256 hash of each file (folders: every file inside) in .claude/tmp/tests.lock.
`verify` checks that no locked file was modified or deleted (exit code 1 otherwise).
`unlock` removes the lock.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / ".claude" / "tmp" / "tests.lock"


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _relative(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def _expand(names: list[str]) -> list[Path]:
    """Turn the given files and folders into a list of files (folders are searched recursively)."""
    paths = []
    for name in names:
        path = Path(name) if Path(name).is_absolute() else ROOT / name
        if path.is_dir():
            paths += [f for f in sorted(path.rglob("*")) if f.is_file() and "__pycache__" not in f.parts]
        else:
            paths.append(path)
    return paths


def lock(names: list[str]) -> int:
    """Store the hash of the given test files, and of every file inside the given folders."""
    if not names:
        print("ERROR: specify at least one test file or folder.")
        return 1
    data = {}
    for path in _expand(names):
        if not path.is_file():
            print(f"ERROR: test file not found: {path}")
            return 1
        try:
            data[_relative(path)] = _hash(path)
        except ValueError:
            print(f"ERROR: the file is outside the project: {path}")
            return 1
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    LOCK.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Locked {len(data)} test file(s).")
    return 0


def verify() -> int:
    if not LOCK.is_file():
        print("ERROR: no test lock found (tests.lock is missing).")
        return 1
    data = json.loads(LOCK.read_text(encoding="utf-8"))
    problems = []
    for rel, expected in data.items():
        path = ROOT / rel
        if not path.is_file():
            problems.append(f"{rel}: deleted")
        elif _hash(path) != expected:
            problems.append(f"{rel}: modified")
    if problems:
        print("ERROR: tests modified after approval:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"OK: {len(data)} test file(s) intact.")
    return 0


def unlock() -> int:
    LOCK.unlink(missing_ok=True)
    print("Test lock removed.")
    return 0


def main() -> int:
    # Always write UTF-8 output, even on the Windows console.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) < 2 or sys.argv[1] not in {"lock", "verify", "unlock"}:
        print(__doc__)
        return 1
    command, args = sys.argv[1], sys.argv[2:]
    if command == "lock":
        return lock(args)
    if command == "verify":
        return verify()
    return unlock()


if __name__ == "__main__":
    sys.exit(main())
