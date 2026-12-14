---
name: setup-project
description: Fills in the project parameters in .claude/CLAUDE.project.md interactively in the chat - overview, Python environment (an existing one, or a new one, possibly self-contained inside the project), execution and cluster manager, project layout, external paths, tests, results conventions. Use it as the first step after installing the kit, before /build-graph, or whenever the user wants to review or change the project parameters. Invoked with /setup-project.
---

# setup-project: fill in the project parameters

Goal: a complete `.claude/CLAUDE.project.md`, written together with the user, so that every later session, `/build-graph` and `/implement-step` know how this project works without asking again.

## Rules
- **Do not read the project's code.** Only look at file and folder **names** in the project root and at a few configuration files (listed in step 1), to propose sensible defaults.
- **Ask, do not assume.** Every value written in the file comes from the user's answers, or from a recommended option they accepted.
- **Choice questions** use `AskUserQuestion`: at most 4 questions per round, recommended option first, marked "(recommended)", with a one-line consequence for each option. The user can always answer in free text.
- **Free-text fields** (names, descriptions, paths) are asked in a plain chat message that lists the fields of the section with an example each; the user answers all of them in one reply. An empty answer, or "skip", leaves the field empty.
- **Keep the file's structure**: change only the values after the field names, and the tables. Do not remove the guiding comments. Never edit section 9 "Tools", except the graphify lines if the environment changes (see step 3).
- Write the file **after each section**, so nothing is lost if the session stops.

## Procedure

### 1. Read and detect
1. Read `.claude/CLAUDE.project.md`. If it does not exist, tell the user to run the kit's `install.py` first, and stop.
2. Note which fields are already filled. If some are, ask whether to **fill only the empty fields** (recommended) or to **review all of them**.
3. Detect, without reading code:
   - top-level folders of the project (names only);
   - environment files: `environment.yml`, `requirements*.txt`, `pyproject.toml`, `setup.cfg`, `.python-version`, and environment folders such as `.venv/` or `venv/`;
   - existing conda environments, if conda is available (`conda env list`);
   - test configuration: `pytest.ini`, `tox.ini`, `[tool.pytest...]` in `pyproject.toml`.
   Use what you find as recommended options in the next steps.

### 2. Overview (section 1)
Ask in one chat message for name, purpose (1–3 lines) and the domain glossary (terms you should know, optional).

### 3. Environment (section 2)
1. Ask the language and version (e.g. Python 3.11). Recommend a version that meets the requirements of the tools the project will use, graphify included.
2. Ask which environment to use, with `AskUserQuestion`. The options depend on what you detected:
   - **"Use an existing environment"**: then ask which one (detected environments as options, or free text for a name or path);
   - **"Create a self-contained environment inside the project"**: e.g. `python -m venv .venv`, `uv venv .venv`, or `conda create -p ./.conda python=<version>` if the user prefers conda. Everything stays in the project folder;
   - **"Create a new named conda environment"**: `conda create -n <name> python=<version>`;
   - **"No virtual environment"**.
3. If the user chose to create one: state the exact command, run it, and install the packages listed in the detected environment files if the user wants. The environment folder inside the project counts as an approved new folder. Then ask, as in `.claude/CLAUDE.md` section 2.6, whether to add it to `.gitignore` (recommended: yes).
4. Derive and write:
   - **Run command prefix**, e.g. `conda run -n my-env python`, `conda run -p ./.conda python`, `.venv/Scripts/python` (Windows) or `.venv/bin/python` (Linux, macOS). Use forward slashes;
   - **Install new packages with**, e.g. `conda run -n my-env python -m pip install <pkg>` or `conda install -n my-env -c conda-forge <pkg>`;
   - **Environment manager**, **name or path**, **target platforms** (ask the last one as a multiple choice).
5. Check that the environment works: `<run command prefix> --version`.
6. If graphify is already installed (section 9) but in a different environment, tell the user: `/build-graph` can reinstall it in the new environment.

### 4. Execution (section 3)
1. Ask where the code runs (local, cluster, both) and what counts as a heavy job.
2. Ask whether a **cluster manager** is used: **"None"** / **"SLURM"** / **"Another one"** (e.g. PBS/Torque, LSF, SGE, HTCondor).
   - **None:** leave "Cluster manager" empty: the whole subsection is then ignored.
   - **Otherwise:** write its name, then ask for the fields of the commented reference (partition, account, QOS, default resources, modules, job script template, submit/monitor/cancel commands, logs folder, rules), and copy them above the comment. Ask "Claude may submit jobs" as a choice: **"Ask first" (recommended)** / **"Never"** / **"Yes, within the default resources"**.

### 5. Project layout (section 4)
1. Propose the table filled with the folders you detected, and the kit defaults (`src/`, `scripts/`, `tests/`, `configs/`, `data/`, `results/`, `docs/`) for the missing parts, with the proposed access (data read-only, everything else read-write).
2. Ask the user to confirm or correct it in one reply. Only record the paths: folders that do not exist yet are created later, when needed and with the user's approval.

### 6. External paths (section 5)
Ask whether the project uses paths outside the project root, and which ones are **read-only** and which **full-access**, each with a short description of what it contains. You may check that each path exists, but **never list or read its contents**.

### 7. Tests (section 6)
Ask the framework (recommend pytest for Python, or what you detected), then derive the command from the run command prefix (e.g. `conda run -n my-env python -m pytest -q`) and ask the markers to exclude by default (e.g. slow, gpu), if any.

### 8. Results conventions (section 7)
Ask the folder structure, the preferred formats, and the default when an output already exists: **"Overwrite"** / **"Skip"** / **"Raise an error"**.

### 9. Project-specific conventions (section 8)
Ask whether anything should differ from the kit rules (e.g. docstring style, line length, an internal library to reuse). Optional.

### 10. Close
1. Show a short summary of the parameters written, and the fields left empty.
2. Suggest the next step: `/build-graph` to set up graphify and build the knowledge graph, then `/implement-step` to start implementing.
