"""Show, pick and close the steps of .claude/PLAN.md without reading the whole plan.

Usage (from the project root):
    python .claude/scripts/plan_step.py show <ID>                 the step's card and its dependencies
    python .claude/scripts/plan_step.py next                      the first pending step whose dependencies are done
    python .claude/scripts/plan_step.py done <ID> "<CHANGELOG title>"   mark the step as done
    python .claude/scripts/plan_step.py list                      compact outline: ID, status, title
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

PLAN = Path(".claude") / "PLAN.md"
OUTLINE_RE = re.compile(r"^- \[(?P<mark>[ xX])\] \*\*(?P<id>\d+(?:\.\d+)*) (?P<title>.+?)\*\*(?P<rest>.*)$")
CARD_RE = re.compile(r"^### (?P<id>\d+(?:\.\d+)*)\b")
DEPENDS_RE = re.compile(r"Depends on:(?P<deps>.*?)(?:Done:|$)")


def read_plan() -> list[str]:
    if not PLAN.is_file():
        sys.exit(f"{PLAN} not found: run /plan-project first.")
    return PLAN.read_text(encoding="utf-8").splitlines()


def outline(lines: list[str]) -> dict[str, dict]:
    """Steps of the outline by ID: line index, done flag, title, dependencies."""
    steps = {}
    for index, line in enumerate(lines):
        match = OUTLINE_RE.match(line.strip())
        if match:
            deps_match = DEPENDS_RE.search(match["rest"])
            deps = re.findall(r"\d+(?:\.\d+)*", deps_match["deps"]) if deps_match else []
            steps[match["id"]] = {"line": index, "done": match["mark"].lower() == "x",
                                  "title": match["title"], "deps": deps, "text": line.strip()}
    return steps


def card(lines: list[str], step_id: str) -> list[str]:
    """The '### <ID> ...' block of the step details, up to the next heading of level 1-3."""
    start = next((i for i, line in enumerate(lines)
                  if (m := CARD_RE.match(line)) and m["id"] == step_id), None)
    if start is None:
        return []
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^#{1,3} ", lines[i])), len(lines))
    return [line for line in lines[start:end]]


def show(lines: list[str], steps: dict, step_id: str) -> None:
    if step_id not in steps:
        sys.exit(f"Step {step_id} not found in {PLAN}.")
    step = steps[step_id]
    print(step["text"])
    for dep in step["deps"]:
        status = "done" if steps.get(dep, {}).get("done") else "NOT DONE"
        print(f"  dependency {dep}: {status} - {steps.get(dep, {}).get('title', 'unknown step')}")
    details = card(lines, step_id)
    print("\n".join(details) if details else "(no detailed card: ask /plan-project to write it)")


def next_step(steps: dict) -> str | None:
    for step_id, step in steps.items():
        if not step["done"] and all(steps.get(dep, {}).get("done") for dep in step["deps"]):
            return step_id
    return None


def mark_done(lines: list[str], steps: dict, step_id: str, title: str) -> None:
    if step_id not in steps:
        sys.exit(f"Step {step_id} not found in {PLAN}.")
    step = steps[step_id]
    if step["done"]:
        print(f"Step {step_id} is already done.")
        return
    line = lines[step["line"]]
    line = line.replace("- [ ]", "- [x]", 1).rstrip()
    line = line if line.endswith(".") else line + "."
    lines[step["line"]] = f'{line} Done: {date.today().isoformat()}, CHANGELOG "{title}"'
    PLAN.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Step {step_id} marked as done.")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if not args or args[0] not in {"show", "next", "done", "list"}:
        print(__doc__)
        return 1
    lines = read_plan()
    steps = outline(lines)
    command = args[0]
    if command == "show" and len(args) == 2:
        show(lines, steps, args[1])
    elif command == "next":
        step_id = next_step(steps)
        if step_id is None:
            print("No pending step with all dependencies done.")
        else:
            show(lines, steps, step_id)
    elif command == "done" and len(args) == 3:
        mark_done(lines, steps, args[1], args[2])
    elif command == "list":
        for step_id, step in steps.items():
            print(f"{'x' if step['done'] else ' '} {step_id} {step['title']}")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
