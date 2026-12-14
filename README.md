# Claude kit

A ready-made set of instructions, skills, agents and hooks that turns [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) into a disciplined coding agent, so you do not have to configure every new project from scratch.

What you get in a project:
- **Test-driven, step-by-step development** with `/implement-step`: you describe what you want in plain words, Claude interviews you to clarify it, a dedicated agent writes the tests, you approve them, another agent writes the code, and the work is verified and logged.
- **A project plan made of atomic steps** with `/plan-project`, implemented one by one and kept up to date as steps are completed.
- **Small, reviewable increments**: each step touches only a few files, so you review a few lines at a time instead of thousands.
- **High-quality code by default**: reuse of existing code, clean-code rules, design patterns, minimal command-line interfaces, clear naming and concise docstrings.
- **Token-efficient navigation** with [graphify](https://github.com/Graphify-Labs/graphify): the codebase becomes a knowledge graph, so Claude opens only the files a task needs, and the graph stays up to date automatically.
- **Repository-first, read-only git**: before changing anything, Claude pulls the latest changes and makes sure the graph is up to date. It never commits, pushes or changes branches: you stay in control of your repository (write commands are also blocked in `.claude/settings.json`). If it creates files that should not be committed, it lists them and asks whether to add them to `.gitignore`. Every code request goes through `/implement-step`, even if you do not type the command.
- **A tidy project**: few, cohesive files (no swarms of tiny scripts, no files thousands of lines long), new folders only with your approval, and exactly the result files you asked for — nothing extra, nothing missing.
- **Concise answers in your language**: Claude replies in the language you write in, at a length that matches the complexity of the topic, while everything written into the project is in English.
- **A project changelog** (`CHANGELOG.md`) recording, for every step, the decisions taken, the tests and the code changed.

## Requirements
- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview). On Windows it relies on Git for Windows (Git Bash), which the kit's hooks use as well.
- Python 3.8 or later, available as `python` or `python3`. The kit's scripts use only the standard library.
- Optional: [graphify](https://github.com/Graphify-Labs/graphify). You do not need to install it beforehand: `/build-graph` asks whether you want it and installs it into the project's environment.

## Installation
```bash
git clone <this-repository-url> claude-kit
python claude-kit/install.py path/to/your/project
```

The installer:
- copies agents, skills, hooks and scripts into the project's `.claude/` folder;
- adds the kit hooks to `.claude/settings.json`, keeping any settings and hooks already there;
- writes the kit instructions into a marked block at the top of `.claude/CLAUDE.md`, keeping any content you already have in that file;
- creates `.claude/CLAUDE.project.md`, only if the project does not have one.

Everything goes into `.claude/`, so the project root stays clean. Projects installed with older kit versions, which had these two files in the root, are migrated automatically: your parameters are moved into `.claude/` and your own rules are kept.

**Updating** a project to the latest kit: `git pull` in the kit folder, then run the same `install.py` command again. Only what belongs to the kit changes:
- **kept as they are:** `PLAN.md`, `CHANGELOG.md`, tests, code, data, results, `graphify-out/`, an interrupted chain in `.claude/tmp/`, your own skills and agents, and your content in `.claude/CLAUDE.md` (outside the kit block) and `.claude/settings.json`;
- **`.claude/CLAUDE.project.md`:** every value is kept; only sections and fields added by newer kit versions are inserted, empty;
- **kit files** (agents, skills, hooks, scripts) are replaced by the new version, and the ones the kit no longer ships are removed. If you had edited one of them, your version is first saved in `.claude/kit-backup/<date-time>/`, and the report says so;
- what the kit installed is recorded in `.claude/.kit-manifest.json`, used by the next update. Running the install twice changes nothing.

Then open the project with Claude Code. In the first session Claude checks whether graphify is installed and, if not, asks whether to install it.

## Usage

### Getting started
Right after installing the kit, open the project with Claude Code and run, in this order:

1. **`/setup-project`** — fills in the project parameters (`.claude/CLAUDE.project.md`) through a short interview in the chat: Python environment, where and how heavy jobs run (with an optional cluster manager such as SLURM), project layout, external paths, test command, results conventions. It can also create the virtual environment for you, for example a self-contained one inside the project folder. Do this **first**: graphify is a Python package, and it is installed into the environment defined here.
2. **`/build-graph`** *(optional)* — installs graphify (after asking you) and builds the knowledge graph of your codebase. Skip it if you do not want graphify: everything else works without it, with Claude using targeted file searches instead of the graph. If graphify has just been installed, start a new session and run `/build-graph` again to build the graph. Later, run it whenever you want to update or rebuild the graph on demand.
3. **`/plan-project`** — run it after building the graph (or right after `/setup-project`, if you skipped graphify). It builds the project plan (`.claude/PLAN.md`) through a short interview: the problem, the approach, the macro components and, inside them, the atomic steps to implement one at a time. It stays at outline level: the technical details of each step are decided later, in that step's own interview. Run it again whenever you want to revise the plan.
4. **`/implement-step <step ID>`** — implement the steps of the plan one by one, e.g. `/implement-step 1.1.1`, as described below. When a step is done, it is marked as such in the plan, and Claude tells you which step comes next.

You can run `/setup-project` again at any time to review or change the parameters. It asks about every field, and each question has a *Skip* option. To fill in a single section or field, name it after the command, e.g. `/setup-project external paths` or `/setup-project run command prefix`.

### Implementing a step
```
/implement-step <step ID from the plan, or description of step to implement>
```
With a plan, pass the step ID (e.g. `/implement-step 2.1.3`): Claude reads the step from `.claude/PLAN.md`. Without a plan, or for something not in it, describe **what** you want, not how: for example, *"Find the occurrences of a template in all the images of a folder and save positions and confidence to a JSON file"*. The chain then runs as follows:

1. **Interview.** Claude asks targeted questions in the chat, as clickable options, to clear up ambiguities, edge cases and design choices. If the step is too large, it proposes splitting it into smaller steps.
2. **Tests.** The `test-writer` agent writes tests that fail until the feature exists.
3. **Your review.** You see the list of tests and either approve or correct them. Once approved, the tests are locked: the code agent cannot change them.
4. **Implementation.** The `developer` agent writes the code until all tests pass. If it believes something should be done differently from, or in addition to, what was agreed, it does not do it: it asks you first.
5. **Verification.** `test-writer` checks the work: tests intact, full test suite passing, compliance with the spec, code quality.
6. **Changelog.** The step is recorded at the top of `CHANGELOG.md`.

**Changes** go through the same command, e.g. `/implement-step save the matching results as CSV instead of JSON`. Claude recognises that it is a change to an existing step and adapts the chain:
- the interview clarifies what changes, what must stay identical, and which other code depends on it. If that code would break, you decide whether to adapt it in the same step or in the next one;
- the tests describing the old behaviour are updated, and you review them as "old → new" next to the new tests. All other tests stay locked, so nothing else can break unnoticed;
- the changelog gets a *Change* entry that refers to the original step.

The chain also works on an empty project: the first step asks you for the language, environment and test framework, and records them in `.claude/CLAUDE.project.md`.

### Knowledge graph (graphify)
- **Build.** `/build-graph` builds it on demand; if there is no graph, Claude also builds it at the start of a session. Large projects are built by the `graph-builder` agent in a separate context, so the conversation stays clean. When the build is done, open `graphify-out/graph.html` in a browser to explore your codebase.
- **Use.** For each request, Claude queries the graph to find the relevant files instead of reading the whole project.
- **Updates.** A hook updates the graph automatically after every change, so you do not need to do anything.
- **Location.** The graph lives in `graphify-out/` in the project root and is **tracked by git by default**, so collaborators get it ready-made. To exclude it, add `graphify-out/` to the project's `.gitignore`.

## What appears in your project
```
your-project/
├── .claude/              ← installed by the kit
│   ├── CLAUDE.md         ← kit instructions (marked block) + your own rules
│   ├── CLAUDE.project.md ← project parameters, filled in over time
│   ├── PLAN.md           ← project plan, with the status of every step
│   └── …                 ← agents, skills, hooks, scripts
├── CHANGELOG.md          ← one entry per completed step
├── graphify-out/         ← knowledge graph (if graphify is installed)
├── src/ …                ← your code
└── tests/ …              ← the tests of every step (they stay in the project)
```

## Kit structure
```
claude-kit/
├── install.py                     installs or updates the kit in a project
└── claude/                        becomes .claude/ in the project
    ├── CLAUDE.md                  general instructions: communication, working style, graphify
    ├── CLAUDE.project.md          template for the project parameters
    ├── settings.json              hook registration
    ├── agents/
    │   ├── test-writer.md         writes the tests and verifies the developer's work
    │   ├── developer.md           implements the code (quality, reuse, naming rules)
    │   └── graph-builder.md       builds the graph of large projects in a separate context
    ├── skills/setup-project/
    │   └── SKILL.md               /setup-project: fill in the project parameters
    ├── skills/build-graph/
    │   ├── SKILL.md               /build-graph: set up graphify and build the graph
    │   └── graphify-setup.md      graphify installation and graph status, read only when needed
    ├── skills/plan-project/
    │   ├── SKILL.md               /plan-project: build or revise the project plan
    │   └── plan-format.md         format of PLAN.md
    ├── skills/implement-step/
    │   ├── SKILL.md               the /implement-step chain
    │   ├── change-steps.md        extra work for changes to existing code, read only for those
    │   ├── cluster-jobs.md        how subagents run heavy jobs on a cluster, read only when needed
    │   ├── spec-template.md       structure of the temporary spec
    │   ├── checklist.md           what to clarify during the interview
    │   └── changelog-format.md    format of CHANGELOG.md entries
    ├── hooks/
    │   ├── protect_tests.py       blocks changes to approved tests
    │   └── tdd_lock.py            locks, verifies and unlocks the tests (hashes)
    ├── scripts/
    │   ├── graph_common.py        shared logic for the graph scripts
    │   ├── graph_status.py        graph status at session start
    │   └── update_graph.py        automatic graph update after changes
    └── tmp/.gitignore             keeps temporary chain files out of git
```

## Customisation
- **Project parameters**: `.claude/CLAUDE.project.md`. Claude reads it in every session. It defines the environment and the command to run code in it, how and where heavy jobs run (including an optional cluster manager such as SLURM, with Claude asking before submitting jobs by default), the project layout with read-only folders, external paths outside the project (read-only or full-access, opened only when needed), the test command, the results conventions and project-specific conventions. Empty fields are fine: Claude asks for them when it needs them.
- **Your own rules for a project**: write them in `.claude/CLAUDE.md` *below* the kit block. The block between the `claude-kit:start` and `claude-kit:end` markers is rewritten at every update, so do not edit inside it.
- **Graph thresholds** (when to build with the subagent, when to rebuild): constants at the top of `.claude/scripts/graph_status.py`.

## Troubleshooting
- **Hooks do not run on Windows:** check that `python` (or `python3`) works in Git Bash, and that Claude Code can find Git for Windows.
- **The graph does not seem up to date:** the outcome of the last automatic update is in `.claude/tmp/graph_update.log`.
- **An interrupted `/implement-step`:** run it again. Claude finds the temporary spec in `.claude/tmp/` and asks whether to resume or discard it.
