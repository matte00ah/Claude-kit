---
name: build-graph
description: Sets up graphify and builds, updates or rebuilds the project's knowledge graph with a single command, running on demand the graphify checks that .claude/CLAUDE.md otherwise runs at session start. Use it after /setup-project, or whenever the user wants to install graphify or (re)build the graph without implementing anything. Invoked with /build-graph.
---

# build-graph: set up graphify and build the knowledge graph

This skill runs, on demand, sections 3.1 and 3.2 of `.claude/CLAUDE.md`. Follow those sections for every detail. This file only sets the order and the differences due to the user asking explicitly.

## Procedure

### 1. Environment
Check section 2 "Environment" of `.claude/CLAUDE.project.md`.
- If it is empty, graphify would not know which Python environment to live in. Ask with `AskUserQuestion`: **"Run /setup-project first" (recommended)** / **"Install graphify as a standalone tool"**. With the first option, tell the user to run `/setup-project` and then `/build-graph` again, and stop.

### 2. Installation
Follow `.claude/CLAUDE.md`, section 3.1, with these differences:
- Run the check even if the status in section 9 "Tools" is already `installed`, to confirm that the recorded graphify command still works (e.g. after an environment change). If it does not work, tell the user and offer to reinstall graphify in the current environment.
- If the status is `not installed, declined by the user`, the user is now explicitly asking for graphify: ask the installation question again.
- **If graphify has just been installed:** the `/graphify` skill becomes available only in a new Claude Code session. Tell the user to start a new session and run `/build-graph` again to build the graph, and stop.

### 3. Graph
Run `python .claude/scripts/graph_status.py` (or `python3`), then act on `action:` as in `.claude/CLAUDE.md`, section 3.2, with these differences:
- **`build` / `rebuild`:** as described there. Follow the `builder:` line: build it yourself with `/graphify .` (`main`), or launch the `graph-builder` subagent (`subagent`). Warn the user beforehand that it may take several minutes.
- **`update` / `ask-update`:** the user asked explicitly, so do not ask again: run `<graphify command> update .`.
- **`none`:** tell the user the graph is up to date, and ask with `AskUserQuestion`: **"Keep it" (recommended)** / **"Rebuild it from scratch"**.

### 4. Close
Tell the user, in 2–3 lines:
- what was done (installed, built, updated, nothing to do);
- that they can explore the graph by opening `graphify-out/graph.html` in a browser;
- that from now on the graph is kept up to date automatically after every change.
