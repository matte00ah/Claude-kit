---
name: setup-project
description: Fills in the project parameters in .claude/CLAUDE.project.md interactively in the chat, asking about every field of every section - overview, Python environment (existing, or new and possibly self-contained inside the project), execution and cluster manager, project layout, external paths, tests, results conventions, project conventions. Optionally fills in a single section or field named after the command. Use it as the first step after installing the kit, before /build-graph, or whenever the user wants to set or review project parameters. Invoked with /setup-project.
argument-hint: [section or field to fill (optional)]
---

# setup-project: fill in the project parameters

Section or field requested with the command: $ARGUMENTS

Goal: a complete `.claude/CLAUDE.project.md`, written together with the user, so that every later session, `/build-graph` and `/implement-step` know how this project works without asking again.

## Scope of this run
- **No argument** (empty, or the placeholder was not replaced): go through **every field of every section** listed in "Field inventory", in order. Do not skip any field on your own: only the user decides what to skip.
- **With an argument:** fill in only what it names. Match it against section numbers and names and field names in the inventory (e.g. `5`, `external paths`, `run command prefix`, `cluster manager`). A section means all of its fields. If the argument matches nothing, or more than one thing, ask the user which section or field they mean, showing the closest matches as options.

## How to ask
- **Every field is an interactive question** with `AskUserQuestion`, **at most 4 questions per round**, grouped by section.
- **Options for each question:**
  - the **recommended value** first, marked "(recommended)": a detected value, a value derived from previous answers, or the kit default;
  - one or two other sensible values, where they exist;
  - for a field that already has a value: **"Keep: <current value>"** as the first option;
  - always a **"Skip"** option: the field is left as it is (empty, or with its current value).
  The user can always type a different value, or a comment, with the free-text answer.
- **Before the first round**, tell the user in one line that they can type "skip section" to skip the rest of a section, or "stop" to save and end.
- **Choice fields** (e.g. environment manager) have fixed options; **free-text fields** (names, paths, descriptions) offer your proposals as options, and the user types their own value if none fits.
- **Do not read the project's code.** To propose values, look only at file and folder **names** in the project root and at the configuration files listed in step 1.
- **Write the file after each section**, so nothing is lost if the session stops. Change only the field values and the table rows; keep the structure and the guiding comments. Never edit section 9 "Tools", except as described in step 3 of the procedure.

## Field inventory

| Section | Fields | Notes |
|---|---|---|
| 1. Overview | Name · Purpose · Domain glossary | Propose the folder name as Name. |
| 2. Environment | Language and version · Environment (manager + name or path) · Run command prefix · Install new packages with · Target platforms | See procedure step 3. Target platforms: multiple choice (Windows, Linux, macOS). |
| 3. Execution | Where the code runs · Heavy jobs · Cluster manager | Where: local / cluster / both. |
| 3. Cluster manager (only if one is used) | Claude may submit jobs · Agent job time limit · Partition / account / QOS · Default resources · Modules to load · Job script template · Submit / monitor / cancel · Job logs folder · Rules | Asked only if "Cluster manager" is not None: otherwise these fields do not apply. Claude may submit jobs: "Ask first" (recommended) / "Never" / "Yes, within the default resources" (the test and developer subagents then submit short test jobs on their own, saving time and tokens). Agent job time limit: asked only with "Yes", default 10 min. Write each answered field above the commented reference. |
| 4. Project layout | Source code · Command-line scripts · Tests · Configuration · Data · Results · Models / checkpoints · Notebooks · Documentation | One question per row; see procedure step 4. |
| 5. External paths | read-only · full-access | See procedure step 5. |
| 6. Tests | Framework · Command · Markers | Command derived from the run command prefix. |
| 7. Results conventions | Folder structure · Preferred formats · If an output already exists | Last one: "Overwrite" / "Skip" / "Raise an error". |
| 8. Project-specific conventions | Conventions that differ from the kit rules | Options: "None" / "Skip"; the user types them as free text. |

## Procedure

### 1. Read and detect
1. Read `.claude/CLAUDE.project.md`. If it does not exist, tell the user to run the kit's `install.py` first, and stop.
2. Detect, without reading code:
   - the project folder name and its top-level folders (names only);
   - environment files: `environment.yml`, `requirements*.txt`, `pyproject.toml`, `setup.cfg`, `.python-version`, and environment folders such as `.venv/` or `venv/`;
   - existing conda environments, if conda is available (`conda env list`);
   - test configuration: `pytest.ini`, `tox.ini`, `[tool.pytest...]` in `pyproject.toml`.
   Use what you find as recommended options.

### 2. Overview
Ask the three fields of section 1.

### 3. Environment
1. **Language and version:** recommend a version that meets the requirements of the tools the project will use, graphify included (see its README).
2. **Environment:** options adapted to what you detected:
   - **"Use an existing environment"**: then ask which one (detected environments as options; free text for another name or path);
   - **"Create a self-contained environment inside the project"**: e.g. `python -m venv .venv`, `uv venv .venv`, or `conda create -p ./.conda python=<version>` if the user prefers conda;
   - **"Create a new named conda environment"**: `conda create -n <name> python=<version>`;
   - **"No virtual environment"**.
   If the user chose to create one: state the exact command, run it, and offer to install the packages listed in the detected environment files. The environment folder inside the project counts as an approved new folder. Then ask, as in `.claude/CLAUDE.md` section 2.7, whether to add it to `.gitignore` (recommended: yes).
3. **Run command prefix** and **Install new packages with:** propose the values derived from the environment (e.g. `conda run -n my-env python` and `conda run -n my-env python -m pip install <pkg>`; `.venv/Scripts/python` on Windows or `.venv/bin/python` on Linux and macOS, with forward slashes). Then check that the environment works: `<run command prefix> --version`.
4. **Target platforms.**
5. If section 9 says graphify is installed, but the environment has changed, tell the user that `/build-graph` can reinstall it in the new environment.

### 4. Project layout
One question per row of the table. Propose the detected folder, or the kit default (`src/`, `scripts/`, `tests/`, `configs/`, `data/`, `results/`, `models/`, `notebooks/`, `docs/`). Options, for example: **"src/, read-write (recommended)"** / **"src/, read-only"** / **"Not used"** / **"Skip"**; the user types another path as free text. Recommend read-only for data, read-write for the rest. Only record the paths: folders that do not exist yet are created later, when needed and with the user's approval.

### 5. External paths
Two questions, one for **read-only** and one for **full-access** paths. Options: **"None"** / **"Skip"**; to add paths, the user types them as free text, one per line, as `absolute path: what it contains`. You may check that each path exists, but **never list or read its contents**. Write each path as an item under the matching entry.

### 6. Tests, results conventions, project-specific conventions
Ask the fields of sections 6, 7 and 8. For the test command, propose the one derived from the run command prefix and the framework (e.g. `conda run -n my-env python -m pytest -q`).

### 7. Close
1. Show a short summary: the fields filled in this run, and the fields still empty.
2. If this was a full run, suggest the next step: `/build-graph` to set up graphify and build the knowledge graph, then `/implement-step` to start implementing.
