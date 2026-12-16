---
name: plan-project
description: Builds the project plan in .claude/PLAN.md through an interview in the chat - goal, macro components, and atomic steps each with a precise card (files, functions, inputs and outputs, edge cases, acceptance criteria) so that every step can be implemented later in a short, fresh chat. Also revises the plan or refines single steps. Use it after /setup-project (and /build-graph, if used), or when the user wants to plan, re-plan, or detail a step. Invoked with /plan-project.
argument-hint: [project description, a change to the plan, or a step ID to refine (optional)]
model: opus
effort: high
---

# plan-project: atomic steps with precise cards

Argument: $ARGUMENTS

Goal: `.claude/PLAN.md` following `plan-format.md` (in this folder). All the thinking happens here, once: later each step is implemented in a fresh chat by reading only its card. **A card that leaves questions open makes the implementation expensive: settle everything now.**

## Modes
- **No plan yet** → full planning (below).
- **Plan exists, argument is a step ID** (e.g. `2.3`) → **refine** that card: check it against the current code (only the files it names, via graph `outline`/`def` or targeted reads), fix what changed (names, signatures, files), ask only what is still open, rewrite the card. Do not touch other steps.
- **Plan exists, other argument or none** → **revise**: ask what to change (add, split, merge, reorder, remove pending steps, re-plan). Done steps (`- [x]`) are never modified. Show the changes, then write.

## How to ask
- Open questions (problem, goal) in a plain message; everything else with `AskUserQuestion`: up to 4 questions per round, recommended option first marked "(recommended)", one line on what each implies.
- **Propose, don't interrogate:** for each choice offer concrete defaults the user can accept in one click. Ask only what changes the result; decide technical details yourself (they go in the card).
- Group questions: one round per section, not one per step.

## Full planning

### 1. Context (cheap)
1. `CLAUDE.project.md` is already in context. Empty overview → suggest `/setup-project`, continue if the user prefers.
2. Existing code: never read the whole codebase. With graphify, `graphify explain` on main folders and `outline` on key files; without, `Glob` the layout and read only module docstrings. Read the first entries of `CHANGELOG.md`, if any. Existing functionality becomes done steps or is left out, as the user prefers.

### 2. Goal and sections
1. Ask: problem and goal, who uses the result, inputs and final outputs at a high level, priorities (e.g. a minimal end-to-end version first), what is out of scope.
2. Propose the macro components (sections) as a numbered list with one line each; the user confirms or corrects.

### 3. Steps and cards, one section at a time
1. Propose the section's atomic steps (title + verifiable outcome) and confirm them.
2. For the section's steps together, settle what the cards need and the user must decide: input/output formats and units, saved outputs (what, where, format, if it exists), parameters and their defaults, behaviour on edge cases, choices between alternative methods, constraints. Ask in one or two rounds with proposed defaults.
3. Decide the rest yourself following `CLAUDE.md` 2.5–2.6 and the conventions of `CLAUDE.project.md`: files to create or extend (reuse existing ones), function names and signatures, test files, acceptance criteria with concrete values.
4. Write the cards (`plan-format.md`). Check each one: could it be implemented in a fresh chat without asking anything? Within the atomic limits?

### 4. Order and close
1. Dependencies in the outline lines; the order respects them, with something working end to end as early as the priorities ask.
2. Show the outline (IDs and titles only) and ask for confirmation; then write `.claude/PLAN.md`.
3. Close in 2–3 lines: number of sections and steps, and how to proceed: start a new chat (`/clear`) and ask "implement step 1.1" (or "next step").
