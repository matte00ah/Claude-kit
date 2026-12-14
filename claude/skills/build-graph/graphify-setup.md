# graphify: installation and graph status

Read only when needed: from `.claude/CLAUDE.md` section 3 (session start), from section 5, or from `/build-graph`.
Everything graphify produces lives in `graphify-out/` in the project root (`graph.json`, `GRAPH_REPORT.md`, `graph.html`): never move it or build it elsewhere. It is tracked by git by default; excluding it is the user's decision.
"`graphify`" means the command recorded in "Tools" of `CLAUDE.project.md` (plain `graphify` if none). Repository: https://github.com/Graphify-Labs/graphify

## Installation
1. **Check** whether graphify runs in the project environment (section 2 of `CLAUDE.project.md`, e.g. `conda run -n my-env graphify --help`) or on the PATH (`graphify --help`), **and** whether the skill exists (`~/.claude/skills/graphify/SKILL.md` or `.claude/skills/graphify/SKILL.md`).
2. **Installed:** write `- graphify: installed (checked YYYY-MM-DD)` and `- graphify command: <command that worked>` in "Tools", then go to "Graph status".
3. **Not installed:** ask with `AskUserQuestion`, `header: graphify`, question (title and text separated by a blank line):
   > **Do you allow Claude to install the graphify skill?**
   >
   > Graphify is a free skill that turns your codebase into a knowledge graph. Once the graph has been built, the coding agent no longer needs to read your entire codebase at the start of every session: it accesses only the documents, files and scripts needed for the task at hand. This makes your agent more token-efficient and also gives you a clear view of your codebase's structure.

   Options **"Yes, install it"** / **"No"**; take free-text comments into account (e.g. where to install).
4. **If accepted**, install:
   - **Environment section empty:** first ask whether to run `/setup-project` (recommended) or install graphify as a standalone tool.
   - **Environment defined** (manager not `none`): check its Python meets graphify's requirement, then install the package `graphifyy` (two "y") with the environment's install command (e.g. `conda run -n my-env python -m pip install graphifyy`). Command: that environment's executable, e.g. `conda run -n my-env graphify`, `.venv/Scripts/graphify` (Windows), `.venv/bin/graphify` (Linux, macOS); forward slashes.
   - **Standalone:** needs `uv` (`uv --version`; if missing: Windows `winget install astral-sh.uv`, macOS `brew install uv`, Linux `curl -LsSf https://astral.sh/uv/install.sh | sh`), then `uv tool install graphifyy` (or `pipx install graphifyy` if pipx exists). Command: `graphify`.
   - **Both:** install the skill with `<command> install` (user profile) or `<command> install --project` if the user wants it only here. Check with `<command> --help`, write `- graphify: installed (YYYY-MM-DD)` and `- graphify command: <command>` in "Tools". Tell the user the skill is available from the next session, when the graph will be built.
5. **If declined:** write `- graphify: not installed, declined by the user (YYYY-MM-DD)`.
6. If `.claude/CLAUDE.project.md` does not exist, create it with the "Tools" section first.

## Graph status
Run `python .claude/scripts/graph_status.py` and act on its `action:` line:

| `action` | What to do |
|---|---|
| `none` | Nothing. |
| `build` (no graph) / `rebuild` (git, more than half the files changed) | Build it, see below. |
| `update` (git, few files changed) | `graphify update .` |
| `ask-update` (non-git, changes more than 5 days after the graph) | Ask with `AskUserQuestion` "Update" / "Skip"; if accepted, `graphify update .` |

**Building** (`build`, `rebuild`): tell the user it may take several minutes. Then follow the `builder:` line:
- `main` (small project): run `/graphify .` yourself;
- `subagent` (large project): launch the `graph-builder` subagent, never `/graphify .` yourself.

At the end, tell the user they can explore the graph by opening `graphify-out/graph.html` in a browser (the only visualisation; install nothing else for it).
