"""Shared helpers for the graphify scripts: project paths, source-file discovery and change detection."""

from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GRAPH_FILE = ROOT / "graphify-out" / "graph.json"
UPDATE_MARKER = ROOT / ".claude" / "tmp" / "graph_updated_at"
EXCLUDED_DIRS = {
    ".git", ".claude", "graphify-out", "__pycache__", ".venv", "venv", "env",
    "node_modules", ".ipynb_checkpoints", ".pytest_cache", ".mypy_cache", ".idea", ".vscode",
}
# Files graphify analyses: code, documentation and configuration. Data and media are ignored.
SOURCE_EXTENSIONS = {
    ".py", ".ipynb", ".js", ".jsx", ".ts", ".tsx", ".java", ".c", ".h", ".cpp", ".hpp", ".cs",
    ".go", ".rs", ".rb", ".php", ".swift", ".kt", ".scala", ".r", ".m", ".jl", ".sh", ".ps1",
    ".sql", ".md", ".rst", ".txt", ".tex", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".json",
    ".pdf", ".docx",
}


def git(*args: str) -> str | None:
    """Run a git command in the project root; return None if git is unavailable or fails."""
    try:
        result = subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True,
            encoding="utf-8", errors="replace", check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout


def is_git_repo() -> bool:
    """Tell whether the project root is inside a git work tree."""
    return git("rev-parse", "--is-inside-work-tree") is not None


def is_source(relative: Path) -> bool:
    """Tell whether a project-relative path is a file graphify analyses."""
    excluded = any(part in EXCLUDED_DIRS for part in relative.parts)
    return not excluded and relative.suffix.lower() in SOURCE_EXTENSIONS


def source_files() -> list[Path]:
    """List the project's source files as relative paths, honouring .gitignore in git projects."""
    if is_git_repo():
        listed = (git("ls-files", "--cached", "--others", "--exclude-standard") or "").splitlines()
        candidates = [Path(name) for name in listed if name.strip()]
        return [path for path in candidates if is_source(path) and (ROOT / path).is_file()]
    found = (path.relative_to(ROOT) for path in ROOT.rglob("*") if path.is_file())
    return [path for path in found if is_source(path)]


def graph_reference_time() -> datetime | None:
    """Return when the graph was last updated (graph file or update marker), or None if there is no graph."""
    if not GRAPH_FILE.is_file():
        return None
    stamps = [GRAPH_FILE.stat().st_mtime]
    if UPDATE_MARKER.is_file():
        stamps.append(UPDATE_MARKER.stat().st_mtime)
    return datetime.fromtimestamp(max(stamps))


def changed_since(reference: datetime) -> set[str]:
    """Return the source files changed after `reference`.

    A file counts as changed if it was modified after `reference`, or (git projects only) if it
    was touched by a commit made after `reference`, which also catches committed deletions.
    """
    changed = {
        path.as_posix() for path in source_files()
        if (ROOT / path).stat().st_mtime > reference.timestamp()
    }
    if is_git_repo():
        log = git("log", f"--since={reference.isoformat()}", "--name-only", "--pretty=format:@%ct") or ""
        commit_is_newer = False
        for line in log.splitlines():
            if line.startswith("@"):
                # --since also includes commits from the same second: keep only later ones.
                commit_is_newer = int(line[1:]) > reference.timestamp()
            elif line.strip() and commit_is_newer and is_source(Path(line.strip())):
                changed.add(line.strip())
    return changed
