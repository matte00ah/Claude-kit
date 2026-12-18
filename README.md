# Claude kit

A ready-made set of instructions, skills and scripts that turns [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) into a disciplined coding agent, so you do not have to configure every new project from scratch.

What you get in a project:
- **Plan once, implement cheaply**: `/plan-project` turns the project into atomic steps, each with a precise card (files, functions, inputs and outputs, edge cases, acceptance criteria). Each step is then implemented in a short, fresh chat by the main agent alone, reading only its card: tests first, then code, then a changelog entry.
- **Token-efficient by design**: no agent chains and no duplicated context. In our benchmark, multi-agent chains used many more tokens than a single agent without a clear gain in code quality.
- **Small, reviewable increments**: each step touches only a few files, so you review a few lines at a time instead of thousands.
- **High-quality code by default**: reuse of existing code, clean-code rules, design patterns, minimal command-line interfaces, clear naming and concise docstrings.
- **Token-efficient navigation** with [graphify](https://github.com/Graphify-Labs/graphify): the codebase becomes a knowledge graph, so Claude opens only the files a task needs, and the graph stays up to date automatically.
- **Repository-first, read-only git**: before changing anything, Claude pulls the latest changes and makes sure the graph is up to date. It never commits, pushes or changes branches: you stay in control of your repository (write commands are also blocked in `.claude/settings.json`). If it creates files that should not be committed, it lists them and asks whether to add them to `.gitignore`.
- **A tidy project**: few, cohesive files (no swarms of tiny scripts, no files thousands of lines long), new folders only with your approval, and exactly the result files you asked for — nothing extra, nothing missing.
- **Concise answers in your language**: Claude replies in the language you write in, at a length that matches the complexity of the topic, while everything written into the project is in English.
- **A project changelog** (`CHANGELOG.md`): a short entry per step with the files, functions and tests changed.

## Requirements
- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview). On Windows it relies on Git for Windows (Git Bash), which the kit's hooks use as well.
- Python 3.8 or later, available as `python` or `python3`. The kit's scripts use only the standard library.
- Optional: [graphify](https://github.com/Graphify-Labs/graphify). You do not need to install it beforehand: `/build-graph` asks whether you want it and installs it into the project's environment.

## Installation
```bash
git clone https://github.com/matte00ah/Claude-kit.git claude-kit
python claude-kit/install.py path/to/your/project
```

The installer:
- copies skills, agents and scripts into the project's `.claude/` folder;
- adds the kit hooks to `.claude/settings.json`, keeping any settings and hooks already there;
- writes the kit instructions into a marked block at the top of `.claude/CLAUDE.md`, keeping any content you already have in that file;
- creates `.claude/CLAUDE.project.md`, only if the project does not have one.

Everything goes into `.claude/`, so the project root stays clean. Projects installed with older kit versions, which had these two files in the root, are migrated automatically: your parameters are moved into `.claude/` and your own rules are kept.

**Updating** a project to the latest kit: `git pull` in the kit folder, then run the same `install.py` command again. Only what belongs to the kit changes:
- **kept as they are:** `PLAN.md`, `CHANGELOG.md`, tests, code, data, results, `graphify-out/`, your own skills and agents, and your content in `.claude/CLAUDE.md` (outside the kit block) and `.claude/settings.json`;
- **`.claude/CLAUDE.project.md`:** every value is kept; only sections and fields added by newer kit versions are inserted, empty;
- **kit files** (skills, agents, scripts) are replaced by the new version, and the ones the kit no longer ships are removed. If you had edited one of them, your version is first saved in `.claude/kit-backup/<date-time>/`, and the report says so;
- what the kit installed is recorded in `.claude/.kit-manifest.json`, used by the next update. Running the install twice changes nothing;
- projects set up with the older multi-agent kit lose `/implement-step` and the `developer` and `test-writer` agents (the test-locking hooks are kept); a copy of the removed files is kept in `.claude/kit-backup/`.

Then open the project with Claude Code. In the first session Claude checks whether graphify is installed and, if not, asks whether to install it.

## Usage

### Getting started
Right after installing the kit, open the project with Claude Code and run, in this order:

1. **`/setup-project`** — fills in the project parameters (`.claude/CLAUDE.project.md`) through a short interview in the chat: Python environment, where and how heavy jobs run (with an optional cluster manager such as SLURM), project layout, external paths, test command, results conventions. It can also create the virtual environment for you, for example a self-contained one inside the project folder. Do this **first**: graphify is a Python package, and it is installed into the environment defined here.
2. **`/build-graph`** *(optional)* — installs graphify (after asking you) and builds the knowledge graph of your codebase. Skip it if you do not want graphify: everything else works without it, with Claude using targeted file searches instead of the graph. If graphify has just been installed, start a new session and run `/build-graph` again to build the graph. Later, run it whenever you want to update or rebuild the graph on demand.
3. **`/plan-project`** — builds the project plan (`.claude/PLAN.md`) through an interview: goal, macro components, atomic steps and, for each step, a precise card. All the decisions are taken here, once, with proposed defaults you can accept in one click. Run it again to revise the plan, or `/plan-project <step ID>` to refine a single card (e.g. after the code it depends on has changed).
4. **Implement the steps**, one per chat: ask *"implement step 1.1"* or *"next step"*. When it is done, start the next one in a new chat (`/clear`).

You can run `/setup-project` again at any time to review or change the parameters. It asks about every field, and each question has a *Skip* option. To fill in a single section or field, name it after the command, e.g. `/setup-project external paths` or `/setup-project run command prefix`.

### Implementing a step
Ask in plain words: *"implement step 2.3"*, *"next step"*, or, outside the plan, describe what you want (*"save the matching results as CSV instead of JSON"*). Claude, alone and in the same chat:
1. reads only the step's card (`python .claude/scripts/plan_step.py show 2.3`) and the code it names; outside the plan, if something that changes the result is unclear, it asks once, with proposed defaults;
2. writes or extends the tests for every acceptance criterion and edge case, and checks that they fail;
3. **describes the tests to you in plain words** (what each one checks, no code) and asks you to approve or correct them;
4. **locks the approved tests**: a hook blocks any change to them while the code is written;
5. writes the code until they pass, then runs the whole test suite;
6. reviews its own diff, checks that the tests are intact, unlocks them, marks the step as done in the plan and adds a short entry to `CHANGELOG.md`;
7. tells you the next step, to start in a new chat.

The approved tests are the contract: if one turns out wrong, Claude stops and asks you before changing it. Existing tests are never weakened to make code pass; they change only when you ask for a different behaviour.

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
│   └── …                 ← skills, agents, scripts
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
    ├── CLAUDE.md                  instructions: communication, how to implement a step, code quality, graphify
    ├── CLAUDE.project.md          template for the project parameters
    ├── settings.json              hook registration and blocked git commands
    ├── agents/
    │   └── graph-builder.md       builds the graph of large projects in a separate context
    ├── skills/setup-project/
    │   └── SKILL.md               /setup-project: fill in the project parameters
    ├── skills/build-graph/
    │   ├── SKILL.md               /build-graph: set up graphify and build the graph
    │   └── graphify-setup.md      graphify installation and graph status, read only when needed
    ├── skills/plan-project/
    │   ├── SKILL.md               /plan-project: build, revise or refine the plan
    │   └── plan-format.md         format of PLAN.md and of the step cards
    ├── hooks/
    │   ├── tdd_lock.py            locks, verifies and unlocks the approved tests (hashes)
    │   └── protect_tests.py       blocks edits to locked tests
    ├── scripts/
    │   ├── plan_step.py           shows one step's card, the next step, marks steps done
    │   ├── graph_common.py        shared logic for the graph scripts
    │   ├── graph_status.py        graph status at session start
    │   └── update_graph.py        automatic graph update after changes
    └── tmp/.gitignore             keeps temporary files out of git
```

## Customisation
- **Project parameters**: `.claude/CLAUDE.project.md`. Claude reads it in every session. It defines the environment and the command to run code in it, how and where heavy jobs run (including an optional cluster manager such as SLURM, with Claude asking before submitting jobs by default), the project layout with read-only folders, external paths outside the project (read-only or full-access, opened only when needed), the test command, the results conventions and project-specific conventions. Empty fields are fine: Claude asks for them when it needs them.
- **Your own rules for a project**: write them in `.claude/CLAUDE.md` *below* the kit block. The block between the `claude-kit:start` and `claude-kit:end` markers is rewritten at every update, so do not edit inside it.
- **Graph thresholds** (when to build with the subagent, when to rebuild): constants at the top of `.claude/scripts/graph_status.py`.
- **Model and effort per skill**: each skill sets the model and the effort level it runs with, in the `model:` and `effort:` fields of its `SKILL.md` header: `/plan-project` uses Opus with high effort (deep reasoning pays off when deciding the whole plan), `/setup-project` Sonnet with low effort and `/build-graph` Sonnet with medium effort (mostly mechanical work). They apply only while the skill runs. Implementing steps uses the session's settings: the default is right for most steps; for a hard one, switch with `/model` and `/effort` (check with `/model` which models your plan includes). If a model is not available on your plan, set `model: inherit`.

## Troubleshooting
- **Hooks do not run on Windows:** check that `python` (or `python3`) works in Git Bash, and that Claude Code can find Git for Windows.
- **The graph does not seem up to date:** the outcome of the last automatic update is in `.claude/tmp/graph_update.log`.
- **A step card is wrong or out of date:** run `/plan-project <step ID>` to refine it, then implement the step in a new chat.
