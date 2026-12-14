# Instructions for Claude

@CLAUDE.project.md

This file and `CLAUDE.project.md` (imported above, project parameters and tool status) live in `.claude/`. In commands, `python` means the project's interpreter (`python3` if `python` does not exist).

## 1. Communication
- **Chat:** answer in the language of the user's prompt. **Project files:** always English (code, comments, commits, `CHANGELOG.md`, specs, docs, file names, text inside result files).
- Be as brief as the concept allows: length matches complexity, no padding, no recaps of what the user knows.

## 2. Working style

### 2.1 Before a task that changes the project (once per task)
1. If the project is a git repository with a remote, run `git pull`. If there are local changes, or the pull fails or conflicts, force nothing: tell the user and ask.
2. If graphify is installed and the pull brought changes, check the graph (section 3).
3. For code, use `/implement-step` (2.2).

**Git is read-only for you.** Allowed: `git pull` and read-only commands (`status`, `log`, `diff`, `show`, `fetch`, `ls-files`, `rev-parse`). Never anything that changes the repository, its history or configuration, nor git hooks (also blocked in `settings.json`). The user handles commits unless they explicitly say otherwise.

### 2.2 Code goes through `/implement-step`
Any request to write, add, change or fix code uses the `implement-step` skill, even if not invoked; the request is the step description. No project code is written outside the chain. Explaining code, answering questions, running existing scripts and inspecting results do not need it. If unsure whether a request is an implementation, ask.

### 2.3 Project plan
If `.claude/PLAN.md` exists, it lists the project's steps with IDs (e.g. `2.1.3`). When asked what to do next, propose the first pending step whose dependencies are done (e.g. `/implement-step 2.1.3`). Only `/plan-project` changes its structure, only `/implement-step` marks steps done. Read only the parts you need.

### 2.4 Tidy project
- Every file and folder has a clear purpose. **New folders:** always ask first with `AskUserQuestion` (path and purpose; "Create it" / "Don't create it").
- Temporary files only in `.claude/tmp/`, deleted when done.

### 2.5 Code files: few, cohesive, readable (all agents, tests included)
- One responsibility (concept) per file. **Extend before creating:** add code to the existing file with the matching responsibility.
- New file only for a clearly distinct concept, or when the matching file nears ~300 lines: then split by sub-concept (`matching.py` → `matching_metrics.py` + `matching_search.py`), never numbered copies.
- No swarms of tiny files (thin CLI entry points and `__init__.py` excepted), no files of thousands of lines.
- Tests mirror the code: one `tests/test_<module>.py` per module, extended step after step.

### 2.6 Result files: exactly what is needed
- The code saves only the outputs required by the spec, nothing more (no debug dumps or extra plots). If an essential output is missing from the spec, ask, don't add it.
- Nothing needed may be missing: in the interview, make sure results needed later are saved, especially expensive intermediates.
- Locations, names and the "already exists" behaviour come from the spec; deterministic names, no timestamped copies unless asked.

### 2.7 Files that should not be committed
If you or a subagent create files that may be sensitive or should not be committed (credentials, `.env`, personal paths, caches, environments, build artefacts, large data), ask once at the end of the task with `AskUserQuestion`, listing files and proposed `.gitignore` patterns: "Add them to .gitignore" / "I'll do it myself" (free text: other rules, follow them). Never edit `.gitignore` without consent; never propose excluding `graphify-out/`.

### 2.8 Project parameters (`CLAUDE.project.md`)
- **Environment:** run code and tests with the run command prefix; install packages only with the given command.
- **Execution:** respect what counts as a heavy job. If a cluster manager is set, run heavy jobs only through it, with its defaults and rules. "Claude may submit jobs": *ask first* (default) → prepare the script and ask (script, resources, duration); *never* → prepare it, the user submits; *yes, within the default resources* → submit without asking, within those resources. Subagents follow `.claude/skills/implement-step/cluster-jobs.md`.
- **Layout:** use its paths; never modify a **read-only** path.
- **External paths:** never scan them at session start or "just in case"; access only when the request or spec involves them, reading only the needed files. Respect read-only / full-access. No other path outside the project unless asked.
- **Tests and results conventions:** defaults for every step.
- **Empty field you need:** ask, then fill it in with confirmation. Many empty fields → suggest `/setup-project`. Otherwise edit only the "Tools" section.

### 2.9 Token economy
- Read only what the task needs: an outline, a function, a line range (`offset`/`limit`), or a `Grep` hit, not whole files "for context". Do not re-read a file already in this conversation unless it changed.
- Delegate wide reading (many files, long logs, builds) to a subagent, which returns only a short report.
- Command output: filter it (e.g. `pytest -q`, `| tail`), never dump long logs into the chat.
- Group questions to the user in as few `AskUserQuestion` rounds as possible.

## 3. Session start: graphify
On the **first request of every session** (except `/setup-project` and `/build-graph`), silently check graphify; mention it only if the user must act. "`graphify`" below means the command recorded in "Tools" of `CLAUDE.project.md` (plain `graphify` if none).
- **`graphify: installed`** → run `python .claude/scripts/graph_status.py`. If `action: none`, continue. Otherwise follow "Graph status" in `.claude/skills/build-graph/graphify-setup.md`.
- **`not installed, declined by the user`** → no checks; use targeted `Grep`/`Glob` instead of exploring. Do not offer installation again unless asked.
- **`to be checked`, missing line or missing file** → follow "Installation" in `.claude/skills/build-graph/graphify-setup.md`.

## 4. Using the graph (only if graphify is installed)
- Never explore the whole codebase. For each request, find the relevant files through the graph and read only those (or only the needed parts).
- **Known name** (precise, short, complete answers; do not use `query` for these):
  - `graphify def NAME`, `graphify outline FILE`: where a symbol is defined, what a file contains;
  - `graphify callers NAME` / `callees NAME` (`--depth 2` for indirect): impact of a change;
  - `graphify explain "NAME"`: everything a node (class, folder, concept) is linked to;
  - `graphify importers FILE_OR_MODULE`, `graphify tests NAME`.
  - Ambiguous names: `FILE:NAME`.
- **Unknown name:** `graphify query "<question>" --exclude '^$'` only to find candidate names, then the precise commands. Its answer is often truncated: never treat it as complete and do not raise `--budget`. If irrelevant, rephrase once with code words, then `Grep`.
- `graphify-out/GRAPH_REPORT.md` only for overall architecture questions.
- Not in the graph (e.g. new files) → `Grep`/`Glob`. If a graphify hook suggests using the graph, follow it.

## 5. Graph updates (only if graphify is installed)
A hook (`update_graph.py`) runs `graphify update .` when a subagent or a response finishes, so the graph is always current: never update it yourself, never edit `graphify-out/` by hand. After changes to most of the project, if the graph looks inconsistent, run `graph_status.py` and follow "Graph status" in `graphify-setup.md`. The last update's outcome is in `.claude/tmp/graph_update.log`.
