# Instructions for Claude

@CLAUDE.project.md

This file and `CLAUDE.project.md` (imported above, project parameters and tool status) live in `.claude/`. In commands, `python` means the project's interpreter (`python3` if `python` does not exist).

## 1. Communication
- **Chat:** answer in the language of the user's prompt. **Project files:** always English (code, comments, commits, `CHANGELOG.md`, `PLAN.md`, docs, file names, text inside result files).
- Be as brief as the concept allows: length matches complexity, no padding, no recaps of what the user knows.
- **Change report.** If you created, modified or deleted files, keep referring to them in the text where you describe the changes, and also end the reply with a **Changes** list, one line per file:
  - **Order:** project files first (`.claude/CLAUDE.md`, `.claude/CLAUDE.project.md`, `.claude/PLAN.md`, `.claude/settings.json`, `.gitignore`), then code files (tests included), then the others.
  - **Code files:** like git, `` `path` +added −removed `` (`git diff --numstat`; a new file: its line count and `−0`; a deleted file: `+0 −<lines>`, deleted).
  - **Other files:** `` `path` — created: <what it is or contains> `` or `` `path` — modified: <what changed and what it brings> ``, a few words.
  - Leave out temporary files in `.claude/tmp/` and `graphify-out/` (updated automatically). No changes → no list.
  ```
  **Changes**
  - `.claude/PLAN.md` — modified: step 2.3 marked as done
  - `CHANGELOG.md` — modified: entry for step 2.3
  - `src/tiles.py` +42 −5
  - `tests/test_tiles.py` +31 −0
  - `configs/tiles.yaml` — created: tiling parameters (size, overlap)
  ```

## 2. Working style

### 2.1 Before a task that changes the project (once per task)
1. If the project is a git repository with a remote, run `git pull`. If there are local changes, or the pull fails or conflicts, force nothing: tell the user and ask.
2. If graphify is installed and the pull brought changes, check the graph (section 3).

**Git is read-only for you.** Allowed: `git pull` and read-only commands (`status`, `log`, `diff`, `show`, `fetch`, `ls-files`, `rev-parse`). Never anything that changes the repository, its history or configuration, nor git hooks (also blocked in `settings.json`). The user handles commits unless they explicitly say otherwise.

### 2.2 Implementing code
Applies to any request to write, change or fix code. You do it yourself, in this chat: no subagents.
1. **What to build.** A plan step ("step 2.3", "next step") → `python .claude/scripts/plan_step.py show <ID>` (or `next`) and work from that card only; dependencies not done → tell the user. A request outside the plan → it is the card: if something that changes the result is unclear, ask once (one `AskUserQuestion` round, proposed defaults); otherwise decide and say what you decided. A request too big for one step (more than ~3 files or ~200 lines) → propose splitting it or `/plan-project`.
2. **Read only what you need:** the files and functions the card names (graph `def`/`outline`, line ranges), nothing else.
3. **Tests first:** extend or create `tests/test_<module>.py` with one test per acceptance criterion and edge case (small synthetic data, deterministic); for a bug, a test that reproduces it. Change existing tests only when the requested behaviour changes, never to weaken them. When the request removes code (a function, class or script), remove the tests that cover only that code, adapt those that also cover code that stays, and drop test fixtures left unused. Run them: they must fail for the right reason.
4. **Test review by the user.** Before any code, describe the tests in the chat **in plain words, without their code**: one line per test saying what it checks (situation → expected result) and which criterion or edge case it covers; for a changed existing test, what it expected before and what it expects now; removed tests in a separate group, each with the reason (e.g. "covered `load_tiles()`, removed in this step"). Then ask with `AskUserQuestion`: "Proceed with the code" / "Fix the tests" (free text: what to change). After fixes, run the tests again and describe the changes the same way.
5. **Lock the tests** once approved: `python .claude/hooks/tdd_lock.py lock <tests folder>` (the tests path of the project layout, e.g. `tests`). From now on a hook blocks any edit to them.
6. **Code** until they pass, following 2.5, 2.6 and 2.10. Then run the whole suite once. **The approved tests are the contract:** never modify them while writing code, nor work around the lock. If a test turns out wrong, or contradicts the card, stop and tell the user why; only if they agree: `tdd_lock.py unlock`, fix it, describe the change as in 4, get it approved, lock again.
7. **Review your diff** once (`git diff`): only needed changes, rules of 2.10 respected, no leftovers (prints, scratch files, unused imports).
8. **Close:** `python .claude/hooks/tdd_lock.py verify` (it must report the tests intact), then `tdd_lock.py unlock`. A plan step → `python .claude/scripts/plan_step.py done <ID> "<changelog title>"`. Add an entry at the top of `CHANGELOG.md` (create it if missing; max ~8 lines):
   ```
   ## <short title> (<YYYY-MM-DD HH:MM>)
   Step: <ID or "outside the plan">. <1–2 lines: what changed and why>
   - `<file>`: `<function>()` created | modified — <what it does>
   - Tests: <n> added/changed in `<test file>`
   ```
   Then 2–3 lines to the user, the next step if any, "start the next step in a new chat (`/clear`)", and the **Changes** list (section 1).

Explaining code, answering questions and running existing scripts need none of this.

### 2.3 Project plan
`.claude/PLAN.md` (if it exists) holds the outline and one card per step. **Never read it whole:** use `plan_step.py show <ID>`, `next` or `list`. Only `/plan-project` changes its structure or cards; only `plan_step.py done` marks steps done. If a card turns out wrong or incomplete, stop and suggest `/plan-project <ID>`.

### 2.4 Tidy project
- Every file and folder has a clear purpose. **New folders:** always ask first with `AskUserQuestion` (path and purpose; "Create it" / "Don't create it").
- Temporary files only in `.claude/tmp/`, deleted when done.

### 2.5 Code files: few, cohesive, readable (tests included)
- One responsibility (concept) per file. **Extend before creating:** add code to the existing file with the matching responsibility.
- New file only for a clearly distinct concept, or when the matching file nears ~300 lines: then split by sub-concept (`matching.py` → `matching_metrics.py` + `matching_search.py`), never numbered copies.
- No swarms of tiny files (thin CLI entry points and `__init__.py` excepted), no files of thousands of lines.
- Tests mirror the code: one `tests/test_<module>.py` per module, extended step after step.
- File names say what the file does (`tile_loader.py`), never step IDs, dates or `new`/`v2`/`final`.

### 2.6 Result files: exactly what is needed
- The code saves only the outputs the card or request specifies, nothing more (no debug dumps or extra plots). If an essential output is missing, ask, don't add it.
- Locations, names and the "already exists" behaviour come from the card or request; deterministic names, no timestamped copies unless asked.

### 2.7 Files that should not be committed
If you create files that may be sensitive or should not be committed (credentials, `.env`, personal paths, caches, environments, build artefacts, large data), ask once at the end of the task with `AskUserQuestion`, listing files and proposed `.gitignore` patterns: "Add them to .gitignore" / "I'll do it myself" (free text: other rules, follow them). Never edit `.gitignore` without consent; never propose excluding `graphify-out/`.

### 2.8 Project parameters (`CLAUDE.project.md`)
- **Environment:** run code and tests with the run command prefix; install packages only with the given command.
- **Execution:** respect what counts as a heavy job. If a cluster manager is set, run heavy jobs only through it, with its defaults and rules. "Claude may submit jobs": *ask first* (default) → prepare the script and ask (script, resources, duration); *never* → prepare it, the user submits; *yes, within the default resources* → submit without asking, within those resources, waiting with one blocking command (e.g. `sbatch --wait`) and reading only the end of the log.
- **Layout:** use its paths; never modify a **read-only** path.
- **External paths:** never scan them at session start or "just in case"; access only when the request or card involves them, reading only the needed files. Respect read-only / full-access. No other path outside the project unless asked.
- **Tests and results conventions:** defaults for every step.
- **Empty field you need:** ask, then fill it in with confirmation. Many empty fields → suggest `/setup-project`. Otherwise edit only the "Tools" section.

### 2.9 Token economy
- Read only what the task needs: an outline, a function, a line range (`offset`/`limit`), or a `Grep` hit, not whole files "for context". Do not re-read a file already in this conversation unless it changed.
- One task per chat: when a step is done, the next one starts in a new chat (`/clear`); `CHANGELOG.md` and the plan carry the memory.
- Subagents only for wide exploration whose result is short (e.g. "where is X handled across the codebase"), never for writing code or tests.
- Command output: filter it (e.g. `pytest -q`, `| tail`), never dump long logs into the chat.
- Group questions to the user in as few `AskUserQuestion` rounds as possible.

### 2.10 Code quality
- **Reuse first:** look for existing code (graph `def`/`callers`, `Grep`) and extend it without changing behaviour for existing callers; no duplicated logic; prefer the standard library or well-established libraries (numpy, scipy, pandas, scikit-learn, pytorch…), never niche ones.
- **Minimal changes:** in existing files change only the lines the task needs; no reformatting or "improvements" elsewhere (mention problems you notice instead).
- **Simple and small:** functions ≤ ~30 lines, ≤ 4–5 parameters (else a `dataclass`), nesting ≤ 3; single responsibility; logic in pure functions, I/O at the edges; named constants, no magic values; no dead or commented-out code; design patterns only when they solve a present problem.
- **Python:** type hints on every signature; concise PEP 257 docstrings (module, functions, classes; `Args`/`Returns`/`Raises` only for what names and types don't say: units, shapes, errors); PEP 8 and the project's conventions; imports at the top (stdlib, third-party, project); `pathlib`, portable paths; `logging` in modules, `print` only in a script's `main()`; specific exceptions with clear messages.
- **Numerical code:** vectorised, no needless copies of large arrays, explicit dtypes, randomness through an injected `np.random.Generator`/seed.
- **Scripts:** one job each; only the parameters asked for (`argparse`), logic in importable functions, `main()` + `if __name__ == "__main__":`.
- **Never** special-case or hard-code values to satisfy the tests: the code must be correct for any valid input.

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
A hook (`update_graph.py`) runs `graphify update .` when a response (or a subagent) finishes, so the graph is always current: never update it yourself, never edit `graphify-out/` by hand. After changes to most of the project, if the graph looks inconsistent, run `graph_status.py` and follow "Graph status" in `graphify-setup.md`. The last update's outcome is in `.claude/tmp/graph_update.log`.
