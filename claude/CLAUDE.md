# Instructions for Claude

@CLAUDE.project.md

This file and `CLAUDE.project.md` (imported above) both live in the project's `.claude/` folder, to keep the project root clean. `CLAUDE.project.md` holds the parameters specific to this project and the status of the tools.
In this file's commands, `python` means the project's Python interpreter: if `python` does not exist, use `python3`.

## 1. Communication

### 1.1 Language
- **In the chat**, always answer in the language of the user's prompt.
- **Everything written into the project is always in English**: code, comments, docstrings, commit messages, `CHANGELOG.md`, temporary specs, documentation, file and folder names, and the text inside result files (column names, labels, metadata).

### 1.2 Style
- Write naturally, fluently and readably, but **as briefly as possible** while still getting the concepts across.
- **Match the length to the complexity** of what you are explaining: a simple step gets a few lines; a difficult concept may take more, as long as every sentence adds something. No padding, no repetition, no recap of what the user already knows.

## 2. Working style

### 2.1 Always work as in a repository
Before starting any task that will change the project (once per task, not before every single edit):
1. **Sync with the remote.** If the project is a git repository with a remote, run `git pull`.
   - If there are uncommitted local changes, or the pull fails or conflicts, **do not force anything** (no `stash`, `reset` or `checkout` of the user's changes): tell the user what happened and ask how to proceed.
   - If the project is not a git repository, or has no remote, skip this step.
2. **Make sure the graph is up to date.** If graphify is installed and the pull brought changes, run `python .claude/scripts/graph_status.py` and act as described in "Graph status" (section 3.2).
3. **Then start the work.** For code, this means the `/implement-step` chain (section 2.2).

**Git is read-only for you.** The user manages commits, branches and pushes, so that your work never conflicts with their repository.
- **Allowed:** `git pull` (step 1 above) and read-only commands such as `git status`, `git log`, `git diff`, `git show`, `git fetch`, `git ls-files`, `git rev-parse`.
- **Never:** `add`, `commit`, `push`, `merge`, `rebase`, `reset`, `checkout`, `switch`, `restore`, `stash`, `branch`, `tag`, `rm`, `mv`, `clean`, or any other command that changes the repository, its history or its configuration. Do not install git hooks either.
- These commands are also blocked in `.claude/settings.json`. If the user wants you to handle commits, they will tell you explicitly and define the rules.

### 2.2 Code requests go through `/implement-step`
- Whenever the user asks to **write, add, change or fix code** (a script, a function, a feature, a bug fix), use the `implement-step` skill, **even if the user did not invoke `/implement-step`**. Use the user's request as the step description.
- This also applies to **changes** to code that already exists (e.g. a step implemented earlier): the skill recognises whether the request is a new step or a change, and adapts the chain accordingly.
- Do not write or modify project code outside the chain. Requests that do not change code (explaining code, answering questions, running existing scripts, inspecting results) do not need the chain.
- If you are not sure whether a request is an implementation request, ask the user.

### 2.3 The project plan
If `.claude/PLAN.md` exists (written by `/plan-project`), it is the outline of the whole project, split into atomic steps with IDs (e.g. `2.1.3`).
- When the user asks what to do next, propose the first pending step whose dependencies are done, with its command (e.g. `/implement-step 2.1.3`).
- Only `/plan-project` changes the structure of the plan, and only `/implement-step` marks steps as done or records a split. Do not edit it otherwise, unless the user asks.
- Read only the parts of the plan the task needs, not the whole file every time.

### 2.4 A tidy project
- Keep the project organised by concept: every file and folder has a clear purpose.
- **New folders:** you may propose them to keep the project organised, but **always ask the user first**, with `AskUserQuestion`. State the path and the purpose; options **"Create it"** / **"Don't create it"**, and the free-text answer for comments.
- **Temporary files** (scratch scripts, debug output, intermediate checks) go only in `.claude/tmp/`, and you delete them when you are done. Never leave them in the project.

### 2.5 Code files: few, cohesive and readable
These rules apply to every agent that writes code, tests included.
- **One responsibility per file:** each file covers one concept (e.g. data loading, template matching, plotting).
- **Extend before creating.** Before creating a file, look for an existing file whose responsibility matches the new code, and add the code there.
- **Create a new file only when:**
  - the new code belongs to a concept clearly distinct from the responsibility of every existing file; or
  - the file where it would belong is already close to the size limit (about 300 lines). In that case split it by sub-concept (e.g. `matching.py` → `matching_metrics.py` + `matching_search.py`), never with numbered or suffixed copies.
- **Avoid both extremes:**
  - no swarms of tiny files holding one or two functions that belong together with others. Thin command-line entry points (only `main()`, as required by the developer rules) and `__init__.py` files are the exception;
  - no huge files: about 300 lines is the soft limit, and a file must never grow to thousands of lines.
- **Tests mirror the code:** one test file per code module (`tests/test_<module>.py`), extended step after step, not one file per function or per step.

### 2.6 Result files: exactly what is needed
- **The code saves to disk only the outputs required by the spec**, as agreed during the interview and checked by the tests. Nothing else: no extra intermediate files, debug dumps, additional plots or tables, even when they seem interesting or useful.
- **If an output seems essential but the spec forgot it**, do not add it: ask the user whether to save it (the main agent asks directly; subagents raise it as a question for the user).
- **Nothing needed may be missing either.** During the interview, make sure every result needed later is saved, especially intermediate results that are expensive to recompute, so that no script has to be run again to produce something that was not saved.
- Results go where the spec says (e.g. a `results/` folder organised by concept), with descriptive and deterministic names. The spec also defines what happens when an output already exists (overwrite, skip or error); no timestamped copies piling up unless the user asked for them.

### 2.7 Files that should not go into the repository
The user decides what goes into `.gitignore`. Still, if you or a subagent create files that may contain sensitive information, or that in general should not be committed, you must tell the user. Typical cases:
- credentials, tokens, API keys, `.env` files or local configuration with personal paths;
- caches, virtual environments, build artefacts, large binary or data files.

Then:
1. Ask with `AskUserQuestion`, **listing the files** (or folders) and the `.gitignore` patterns you propose. Options:
   - **"Add them to .gitignore"**: you add the proposed patterns to the project's `.gitignore`, creating it if missing;
   - **"I'll do it myself"**: you change nothing.
   With the free-text answer the user can ask you to do it with different rules (other patterns, other files): follow them.
2. Ask once per task, grouping all the files together, at the end of the task. In the `/implement-step` chain this happens in Phase 8.
3. Never edit `.gitignore` without the user's consent, and never propose to exclude `graphify-out/` (section 3).

### 2.8 Project parameters (`CLAUDE.project.md`)
`CLAUDE.project.md` holds the parameters of this project. Follow them:
- **Environment (section 2):** run project code, scripts and tests with the **run command prefix**, so they always use the project's environment. Install new packages only with the given install command.
- **Execution (section 3):** respect what counts as a heavy job.
  - **Cluster manager:** if the field is empty, the project uses no cluster manager: ignore the whole subsection. Otherwise run heavy jobs only through that manager, with its default resources, modules and job script template, and follow its rules (e.g. never run heavy jobs on the login node).
  - **Submitting jobs:** follow "Claude may submit jobs". With **ask first** (the default), prepare the job script and ask with `AskUserQuestion` before submitting, stating the script, the resources requested and the estimated duration. With **never**, prepare the script and let the user submit it.
- **Project layout (section 4):** use these paths for code, tests, data and results. Never modify a path marked **read-only**.
- **External paths (section 5):** paths outside the project root, not indexed by graphify.
  - **Never scan or list them at session start**, nor "just in case". Access them only when the user's request or an approved spec explicitly involves them, and then read only the specific files needed.
  - **read-only** paths: read, never write, modify or delete. **full-access** paths: you may also write there, following the usual rules.
  - Never access any other path outside the project root unless the user asks you to.
- **Tests (section 6)** and **results conventions (section 7):** use them as defaults in every step, without asking again.
- **Empty fields:** if you need a field that is empty, ask the user and, once they answer, fill it in after their confirmation. If many fields are empty (e.g. a newly installed project), suggest running `/setup-project` instead. Apart from this and from section 9 "Tools", do not edit `CLAUDE.project.md`.

## 3. Session start: graphify

Graphify turns the codebase into a knowledge graph, so you can find the files a task needs without reading the whole project.
- **Fixed location:** everything graphify produces lives in `graphify-out/` in the project root (`graph.json`, `GRAPH_REPORT.md`, `graph.html`). Never move it or build the graph elsewhere: scripts and agents look for it there.
- `graphify-out/` is **tracked by git by default**. Do not add it to `.gitignore`: whether to exclude it is the user's decision.
Repository and instructions: https://github.com/Graphify-Labs/graphify

On the **first request of every session**, before working on the task, run checks 3.1 and 3.2. They are quick checks: do not mention them to the user unless they require action on the user's part. The user can also run them on demand with the `/build-graph` skill. **Skip them** when the request is `/setup-project` (the environment graphify needs may not be defined yet) or `/build-graph` (which runs them itself).

**The graphify command.** graphify may be installed in the project's virtual environment, where a plain `graphify` is not on the PATH. So in this file `graphify` means **the command recorded in the "Tools" section** of `CLAUDE.project.md` (`- graphify command:`, e.g. `conda run -n my-env graphify`). If none is recorded, use `graphify`.

### 3.1 Installation (once per project)
Read the `graphify:` line in the "Tools" section of `CLAUDE.project.md`, which is already in your context. **Do not run any command if the status is already known.**

- **`installed`** → go to 3.2.
- **`not installed, declined by the user`** → skip 3.2 and section 4. Work normally, using targeted searches (`Grep`, `Glob`) instead of exploring the whole codebase. Do not offer the installation again unless the user asks for it.
- **`to be checked`, missing line, or missing `CLAUDE.project.md`** → check once:
  1. Check whether graphify can be run, both in the project environment (section 2 of `CLAUDE.project.md`, e.g. `conda run -n my-env graphify --help`) and on the PATH (`graphify --help`), **and** whether the skill is installed, i.e. whether `~/.claude/skills/graphify/SKILL.md` or `.claude/skills/graphify/SKILL.md` exists.
  2. **If it is installed:** write `- graphify: installed (checked YYYY-MM-DD)` and `- graphify command: <the command that worked>`, then go to 3.2.
  3. **If it is not installed:** ask the user with `AskUserQuestion`.
     - `header`: `graphify`
     - `question`: the following title and text, separated by a blank line:
       > **Do you allow Claude to install the graphify skill?**
       >
       > Graphify is a free skill that turns your codebase into a knowledge graph. Once the graph has been built, the coding agent no longer needs to read your entire codebase at the start of every session: it accesses only the documents, files and scripts needed for the task at hand. This makes your agent more token-efficient and also gives you a clear view of your codebase's structure.
     - Options: **"Yes, install it"** / **"No"**. To comment, the user uses the free-text answer (e.g. to say where to install the skill). In that case take the comment into account and proceed accordingly, asking for confirmation if needed.
  4. **If the user accepts**, install as follows.
     **Where:** graphify is a Python package and needs a Python environment.
     - **If section 2 "Environment" of `CLAUDE.project.md` is empty**, ask the user first whether to run `/setup-project` to define the project environment (recommended, e.g. for a self-contained environment inside the project), or to install graphify as a standalone tool.
     - **If an environment is defined** (manager other than `none`), install graphify **into it**:
       - **Package:** with the environment's install command, e.g. `conda run -n my-env python -m pip install graphifyy` or `.venv/Scripts/python -m pip install graphifyy` (the name has two "y"s). Check first that the environment's Python version meets graphify's requirement (see its README).
       - **Command:** the graphify executable of that environment, e.g. `conda run -n my-env graphify`, `.venv/Scripts/graphify` (Windows) or `.venv/bin/graphify` (Linux, macOS). Use forward slashes.
     - **Otherwise** (manager `none`, or the user chose a standalone tool), install it as an isolated tool, as below; the command is then `graphify`.
     **Standalone tool:**
     - **Prerequisite `uv`:** check with `uv --version`. If missing, install it with the command for the operating system:
       - Windows: `winget install astral-sh.uv`
       - macOS: `brew install uv`
       - Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
       As an alternative to `uv`, if `pipx` is already available, use `pipx install graphifyy`.
     - **Package:** `uv tool install graphifyy`.
     **In both cases:**
     - **Skill:** `<graphify command> install`, which installs it in the user profile, valid for every project. If the user asked to install it only for this project, use `graphify install --project` instead.
     - Check with `<graphify command> --help`, then write `- graphify: installed (YYYY-MM-DD)` and `- graphify command: <command>` in the "Tools" section of `CLAUDE.project.md`.
     - Tell the user that the skill will be available from the **next session** and that the graph will be built then (or right away, if the skill is already loaded).
  5. **If the user declines:** write `- graphify: not installed, declined by the user (YYYY-MM-DD)`.
  6. If `.claude/CLAUDE.project.md` does not exist, create it with the "Tools" section before writing the status.

### 3.2 Graph status (every session, only if graphify is installed)
Run `python .claude/scripts/graph_status.py`, which prints a few lines with the recommended action. Then act on the `action:` line.

| `action` | Meaning | What to do |
|---|---|---|
| `none` | The graph is up to date | Nothing. |
| `build` | The graph does not exist | Build it (see "Who builds the graph" below). |
| `update` | Git project, few files changed since the graph was last updated | Run `graphify update .`, which reprocesses only the changed files. |
| `rebuild` | Git project, more than half of the files changed | Full rebuild (see "Who builds the graph" below). |
| `ask-update` | Non-git project, files changed more than 5 days after the graph | Ask with `AskUserQuestion` whether to update the graph: options **"Update"** / **"Skip"**; to comment, the free-text answer. If the user accepts, run `graphify update .`. |

**Who builds the graph** (`build` and `rebuild`). The script measures the project without reading the files for you, and prints a `builder:` line:
- **`builder: main`** (small project): run `/graphify .` yourself.
- **`builder: subagent`** (large tree, or few but massive files): launch the `graph-builder` subagent, so that what it reads while building does not fill this conversation. Do not run `/graphify .` yourself.

In both cases, before starting, tell the user that the build may take several minutes, depending on the size of the codebase. When it is done, tell them they can explore the graph by opening `graphify-out/graph.html` in a browser.
Graphify does not offer a real-time view of the build: the only visualisation is `graph.html`, to be opened at the end. Do not install other software to get one.

## 4. Using the graph (only if graphify is installed)
- **Do not read or explore the whole codebase** at the start of a session or a task.
- **For each request**, identify the relevant files by querying the graph, then read **only** those files (or only the parts you need):
  - **If you know the name** of the function, class or file, use the precise commands. Their answers are short and complete, so do not use `query` for these questions:
    - `graphify def NAME` and `graphify outline FILE`: where a symbol is defined and what a file contains;
    - `graphify callers NAME` and `graphify callees NAME`: who uses a function and what it uses, to assess the impact of a change (add `--depth 2` for indirect callers);
    - `graphify explain "NAME"`: everything a class or another node (e.g. a folder or a concept) is linked to;
    - `graphify importers FILE_OR_MODULE`: who depends on a module;
    - `graphify tests NAME`: which tests cover a function.
    - If several symbols share the name, use `FILE:NAME` (e.g. `windows.py:from_bounds`).
  - **If you do not know the name**, run `graphify query "<question in natural language>" --exclude '^$'` **only to find candidate names**, then continue with the precise commands. `--exclude '^$'` hides library and type nodes (e.g. `numpy`, `Path`), which have no source file.
    - The answer of `query` is often truncated and without links: never treat it as a complete list, and do not raise `--budget` to get the rest.
    - If the first results are not relevant, rephrase the question once with words likely to appear in the code, then use `Grep`.
- `graphify-out/GRAPH_REPORT.md` is only for questions about the overall architecture: do not read it for every task.
- If the graph does not contain what you are looking for (e.g. newly created files), use a targeted search with `Grep` or `Glob`.
- If a graphify hook suggests using the graph instead of reading or searching files, follow the suggestion.

## 5. Updating the graph after changes (only if graphify is installed)
- **The graph is updated automatically** by a hook (`.claude/scripts/update_graph.py`, registered in `.claude/settings.json`). It runs when a subagent finishes (e.g. `developer`, `test-writer`) and when you finish a response. If source files changed since the last update, it runs `graphify update .`, which reprocesses only those files. **You do not need to update the graph yourself** after your changes.
- So in the `/implement-step` chain the graph is already up to date when `test-writer` verifies the developer's work.
- **Exception: changes to most of the project** (large refactorings, mass renames). The incremental update still works, but if the graph seems inconsistent afterwards, run `python .claude/scripts/graph_status.py` and follow "Who builds the graph" for a full rebuild.
- If you suspect the automatic update failed, the outcome of its last run is in `.claude/tmp/graph_update.log`.
- **Never edit the files in `graphify-out/` by hand.** Graphify already handles incremental updates, and a manual edit could make the graph inconsistent.
