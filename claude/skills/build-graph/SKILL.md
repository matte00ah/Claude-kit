---
name: build-graph
description: Sets up graphify and builds, updates or rebuilds the project's knowledge graph with a single command, running on demand the graphify checks that .claude/CLAUDE.md otherwise runs at session start. Use it after /setup-project, or whenever the user wants to install graphify or (re)build the graph without implementing anything. Invoked with /build-graph.
model: sonnet
effort: medium
---

# build-graph: set up graphify and build the knowledge graph

Follow `graphify-setup.md` (in this skill's folder) for every detail. This file only sets the order and the differences due to the user asking explicitly.

## 1. Environment
If section 2 "Environment" of `.claude/CLAUDE.project.md` is empty, ask with `AskUserQuestion`: **"Run /setup-project first" (recommended)** / **"Install graphify as a standalone tool"**. With the first option, tell the user to run `/setup-project` and then `/build-graph` again, and stop.

## 2. Installation
Follow "Installation", with these differences:
- Run the check even if "Tools" already says `installed`, to confirm the recorded command still works. If it does not, tell the user and offer to reinstall in the current environment.
- If the status is `not installed, declined by the user`, ask the installation question again.
- **Just installed:** `/graphify` is available only in a new session. Tell the user to start one and run `/build-graph` again, and stop.

## 3. Graph
Follow "Graph status", with these differences:
- `update` / `ask-update`: the user asked explicitly, so do not ask: run `<graphify command> update .`.
- `none`: tell the user the graph is up to date and ask **"Keep it" (recommended)** / **"Rebuild it from scratch"**.

## 4. Close
In 2–3 lines: what was done; that `graphify-out/graph.html` shows the graph in a browser; that the graph is now kept up to date automatically.
