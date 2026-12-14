---
name: implement-step
description: Implements a small code step (one or a few files) test-first, running the whole chain, both for new features and for changes to code from previous steps. Interviews the user in the chat to define the specifications, has the test-writer agent write the tests and the user approve them, has the developer agent implement the code, has the work verified, and records everything in CHANGELOG.md. Use it when the user wants to add, change or fix a feature, even in an empty project, or invokes /implement-step followed by the description of the step.
argument-hint: [description of step to implement, or a step ID from the plan]
---

# implement-step: from request to tested code

Step description: $ARGUMENTS

**No description** (empty or placeholder, or an automatic trigger that does not say what to implement): write exactly this and stop:
> No description of the step to implement was provided: please provide a detailed description of what you want to implement.

Restart from here with the user's reply.

## Roles and files
- **User:** says *what* they want, no technical details. **You:** interview, decide files and functions, write the spec, coordinate the subagents (they cannot call each other), write the changelog. You never write tests or code.
- **`test-writer`:** writes the tests, later verifies the work. **`developer`:** implements until the tests pass; cannot touch them.
- Files: `.claude/tmp/spec-in-progress.md` (temporary spec, structure in `spec-template.md`, deleted at the end); `.claude/tmp/tests.lock` (hashes of approved tests, removed at the end); `tests/…` (stay); `CHANGELOG.md` in the root (format in `changelog-format.md`).
- The graph is updated by a hook when each subagent finishes: never update it yourself.

## Principles
- **Small steps:** at most 3 code files (tests excluded), ≈200 lines, one main behaviour. Larger → propose a split.
- Ask only about effects visible to the user; never ask what you can read in the code or in `CLAUDE.project.md`. Only confirmed or explicitly delegated requirements go into the spec.
- **Context economy:** read files only in the parts you need (graph `outline`/`def`, line ranges). Pass subagents **paths**, never file contents or summaries. Read `checklist.md`, `spec-template.md` and `changelog-format.md` once each, when their phase arrives.
- **Change requests** (`type: change`, they alter what existing code does): also follow `change-steps.md`, read only for that type.

## Phase 0: context
1. Sync and check the graph (`CLAUDE.md` 2.1).
2. If `.claude/tmp/spec-in-progress.md` exists, ask (`AskUserQuestion`) whether to **resume** from its `status` or **discard** it (delete it and run `python .claude/hooks/tdd_lock.py unlock`).
3. **Plan link**, only if `.claude/PLAN.md` exists. A step ID → read only that step and use its title, outcome and notes (unknown ID: show the nearest pending steps; already done: offer a `type: change`; dependencies not done: list them and ask). Free text → if it clearly matches a pending step, use it; if it might, ask. Record `plan-step:` in the spec.
4. Find the relevant files with the graph (`CLAUDE.md` 4) or targeted searches. Read only the first 3 entries of `CHANGELOG.md`.
5. From `CLAUDE.project.md` (already in context) note the missing fields the step needs (language, environment, test framework, layout).

## Phase 1: type and plan (for you)
1. Decide `type: new | change` (unclear → ask). For a change, see `change-steps.md` Phase 1.
2. Plan files, functions, estimated lines, applying `CLAUDE.md` 2.4–2.6: reuse existing code; extend files before creating; short descriptive file names, never with step/ticket/version codes (`developer.md` rule 7); only essential CLI parameters; new folders need approval; list every output file the code will write.
3. Over the limits → propose a sequence of steps (title + one line each) with `AskUserQuestion`; continue only with the first, the rest goes in "Out of scope". If the step is from the plan, write the split there once confirmed (first part keeps the ID, the others get the next free IDs; see `plan-project/plan-format.md`).

## Phase 2: interview
1. Apply `checklist.md` and build a queue of points: **blocking** (no tests without it), **important**, **minor**. Include design choices, optimisations, unmentioned use cases, and always the **outputs to save** (what, where, format, if it already exists, nothing missing, nothing extra). Empty project or missing fields: ask for them in the first round, with recommended values.
2. Rounds of `AskUserQuestion`, **up to 4 questions each, as few rounds as possible**. Each question stands on its own, has 2–4 exclusive options, the recommended one first marked "(recommended)", one line on what each implies. Edge cases with a concrete example; optimisations only as questions.
3. Track every question and answer (they go into spec and changelog). "You decide" → recommended option, marked `(delegated)`. If the user is in a hurry, minor points may stay open; blocking ones never. Step grows too much → back to Phase 1.

## Phase 3: spec
1. Write the spec following `spec-template.md`, `status: spec-ready`. Check "Ready for tests" in `checklist.md`; doubts → Phase 2.
2. Short summary to the user: what the code will do, files involved, number of acceptance criteria. Ask "Proceed with the tests" / "I want to change something".

## Phase 4: tests
1. Launch `test-writer` in **writing mode** with the spec path.
2. Check that every acceptance criterion is covered and the tests fail for the right reason; otherwise send it back with precise instructions. `status: tests-written`.

## Phase 5: test review
1. List the tests in plain language, one or two lines each, with the criterion covered (same text as the changelog).
2. `AskUserQuestion`: "Proceed with the implementation" / "Fix the tests". Fixes → update spec and decision log if a requirement changes, relaunch `test-writer`, repeat.
3. Approved → lock **all** the project's tests: `python .claude/hooks/tdd_lock.py lock <test folder> [other test files]`. `status: tests-approved`.

## Phase 6: implementation
1. Launch `developer` with the paths of spec and test files.
2. **Test reported wrong:** unlock nothing yourself; show it to the user. If it must be fixed: unlock, `test-writer` fixes it, Phase 5 re-approval, lock again.
3. **`PLAN ISSUES`:** show them with a proposed fix, "Accept the fix" / "Keep the plan"; if accepted, update the spec and relaunch.
4. **Developer questions** (blocking first): one `AskUserQuestion` each with context, proposal and consequence; options "Accept" / "Reject" (the developer's recommendation marked "(recommended)"); discuss free-text comments until accept or reject. Record as `D-n (implementation)` in the decision log. Accepted and changing observable behaviour → unlock, update tests, Phase 5, lock. Then relaunch `developer` with the decisions.
5. `status: implemented`.

## Phase 7: verification
1. `python .claude/hooks/tdd_lock.py verify`: modified or deleted tests → fail.
2. Launch `test-writer` in **verification mode** with spec, tests and the developer's modified files. "Needs fixes" → relaunch `developer` with the issues and verify again; after 3 failed rounds ask the user. "OK" → `status: verified`.

## Phase 8: changelog and close
1. Local time: `python -c "import datetime; print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))"`.
2. Add the entry **at the top** of `CHANGELOG.md` (create it if missing), exactly as in `changelog-format.md`, from spec, decision log, approved tests and developer report.
3. `FILES TO KEEP OUT OF GIT` from the developer, or created by you → ask as in `CLAUDE.md` 2.7.
4. If `.claude/PLAN.md` exists: mark the linked step `- [x]` + `Done: <date>, CHANGELOG "<title>"`; an unplanned step → ask "Add it to the plan" / "Leave the plan as it is", proposing a section.
5. Spec "Project setup" has parameters missing from `CLAUDE.project.md` → write them there after confirmation.
6. Only now: `python .claude/hooks/tdd_lock.py unlock` and delete the spec.
7. Close in 2–3 lines and give the next step (next pending plan step with its command, or the next part of a split). Add that the user can start the next step in a **new conversation** (`/clear`): everything needed is in `CHANGELOG.md` and the plan, and a fresh context costs far fewer tokens.
