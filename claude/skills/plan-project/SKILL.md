---
name: plan-project
description: Builds the project plan in .claude/PLAN.md through an interview in the chat - the problem, the approach, the macro components and the atomic steps to implement one by one with /implement-step. Stays at outline level, leaving implementation details to each step's own interview. Also revises an existing plan. Use it after /setup-project (and after /build-graph, if graphify is used: the graph is optional), or when the user wants to plan or re-plan the project. Invoked with /plan-project.
argument-hint: [short description of the project or of the change to the plan (optional)]
---

# plan-project: plan the project as atomic steps

Description passed with the command: $ARGUMENTS

Goal: `.claude/PLAN.md`, an outline of the whole project split into **atomic steps**, each one implementable with `/implement-step <step ID>`. Format: `plan-format.md` (in this folder).

## Level of detail: outline only
This interview decides **what** has to be built and in which order, **not how**.
- **Ask about:** the problem and the goal, who uses the result, the inputs and the expected outputs at a high level, the main phases of the work, priorities, constraints that change the plan (e.g. hard deadlines, a cluster for heavy jobs), what is out of scope.
- **Do not ask about** algorithms, parameters, thresholds, formats, file names, function names or edge cases: they are decided in each step's interview with `/implement-step`. If the user brings them up, record them as a one-line note on the relevant step, and move on.
- A good test: if an answer would change only **how** one step is implemented, and not **which** steps exist or their order, it does not belong here.

## How to ask
- Use `AskUserQuestion`, at most 4 questions per round, the recommended option first, marked "(recommended)", with a one-line consequence for each option. The user can always answer in free text.
- Open questions (the problem, the goal) are asked in a plain chat message, and the user answers in free text.
- Keep the interview short: a few rounds to understand the project, then proposals for the user to confirm or correct. Proposing is faster for the user than describing from scratch.

## Procedure

### 1. Context
1. Read `.claude/CLAUDE.project.md` (already in your context): overview, environment, execution, layout, results conventions. If the overview is empty, suggest running `/setup-project` first, but continue if the user prefers.
2. If `.claude/PLAN.md` already exists, this is a **revision**: go to "Revising an existing plan".
3. If the project already contains code, find out what exists **without reading the whole codebase**:
   - **with graphify** (installed, and `graphify-out/graph.json` exists): query the graph as described in `.claude/CLAUDE.md`, section 4 (e.g. `graphify explain` on the main folders, `graphify query ... --exclude '^$'` only to find names);
   - **without graphify** (not installed, declined, or no graph yet): list the folders and files of the project layout with `Glob`, read only the module docstrings or the first lines of the main files, and use `Grep` for targeted searches;
   - in both cases, read the first entries of `CHANGELOG.md`, if it exists.
   Existing functionality becomes steps marked as done, or is left out of the plan, as the user prefers. The plan never requires graphify: without it, this step is just a little slower.

### 2. Understand the project
Ask, in the first rounds:
- the **problem** and the **goal** (start from the description passed with the command, if any): what the finished project does, and for whom;
- the **inputs** and the **expected final outputs**, at a high level (e.g. "orbital images" → "map of detected craters with confidence");
- the **main phases** the user already has in mind, if any;
- **priorities**: what has to work first, e.g. a minimal end-to-end version before the refinements;
- **what is out of scope**.

### 3. Macro components (sections)
Propose the sections: each one is a macro component with a clear purpose (e.g. "Data loading and preprocessing", "Detection", "Evaluation", "Reporting"), in a sensible order. Show them as a short numbered list, with one line of purpose each, and ask the user to confirm or correct them (add, remove, merge, rename, reorder).

### 4. Sub-components and steps
For **one section at a time**:
1. Propose its sub-sections, if useful, and its atomic steps, in order, each with a title and its verifiable outcome, following `plan-format.md`.
2. Check that every step is atomic. A step that would touch many files or several behaviours is split, and a step too small to be worth its own tests is merged with its neighbour.
3. Ask the user to confirm or correct the section's steps before moving on.

### 5. Order and dependencies
1. Add the dependencies between steps.
2. Check that the order respects them, and that the first steps produce, as early as possible, something that works end to end (even if minimal), when the user asked for that priority.
3. Show the outline in compact form (IDs and titles only) and ask for the final confirmation.

### 6. Write and close
1. Write `.claude/PLAN.md` following `plan-format.md`.
2. Tell the user, in 2–3 lines: the number of sections and steps, and the first step to implement, with the command to run it, e.g. `/implement-step 1.1.1`.

## Revising an existing plan
When `.claude/PLAN.md` already exists:
1. Ask what the user wants to change, unless the description passed with the command already says it: add a section or steps, split, merge or reorder steps, remove steps that are no longer needed, or re-plan the remaining work.
2. **Never modify or remove done steps** (`- [x]`): they record what has been implemented.
3. Follow the ID rules of `plan-format.md`: existing IDs never change, new steps get the next free number.
4. Show the changes (added, modified, removed steps) and ask for confirmation before writing.
