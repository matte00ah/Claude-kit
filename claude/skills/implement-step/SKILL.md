---
name: implement-step
description: Implements a small code step (one or a few files) test-first, running the whole chain, both for new features and for changes to code from previous steps. Interviews the user in the chat to define the specifications, has the test-writer agent write the tests and the user approve them, has the developer agent implement the code, has the work verified, and records everything in CHANGELOG.md. Use it when the user wants to add, change or fix a feature, even in an empty project, or invokes /implement-step followed by the description of the step.
argument-hint: [description of step to implement, or a step ID from the plan]
---

# implement-step: from request to tested code

Step description passed with the command: $ARGUMENTS

## Initial check: a description is required
Before anything else, check that there is a description of the step.
- If the skill was invoked with the `/implement-step` command and the description above is empty (or the placeholder was not replaced), write **exactly** this message in the chat and stop, doing nothing else:

  > No description of the step to implement was provided: please provide a detailed description of what you want to implement.

  When the user replies with the description, start again from here using their reply.
- If the skill was triggered automatically by a request in the conversation, that request is the description. If it does not describe what to implement, behave as in the previous case.

## Steps from the project plan
If `.claude/PLAN.md` exists (written by `/plan-project`), link the step to the plan:
- **The description is a step ID** (e.g. `2.1.3`): read that step in `.claude/PLAN.md` and use its title, its outcome and its notes as the description. Then:
  - if the ID does not exist, tell the user and show the pending steps closest to it;
  - if the step is already done (`- [x]`), tell the user, and ask whether they want a change to it instead (`type: change`);
  - if some of its dependencies are not done yet, list them and ask whether to proceed anyway or to implement them first.
- **The description is free text:** check whether it matches a pending step of the plan. If it clearly does, use that step; if it might, ask the user. If it matches no step, treat it as an unplanned step: at the end of the chain you will ask whether to record it in the plan.
- Record the linked step ID as `plan-step:` in the spec, and keep the plan's outcome as the starting point of the interview: the interview then decides how to implement it.

## Roles
- **The user** describes **what** they want to achieve, without technical details.
- **You, the main agent:**
  - interview the user;
  - decide the technical plan (files and functions);
  - write the temporary spec;
  - **coordinate** the `test-writer` and `developer` subagents;
  - write the changelog.
  Subagents cannot call each other: every hand-off goes through you.
- **`test-writer`:** writes the tests from the spec, and later verifies the developer's work.
- **`developer`:** implements the code so that the tests pass; it cannot modify them.

## Files used by the chain
| File | Role | Lifetime |
|---|---|---|
| `.claude/tmp/spec-in-progress.md` | Temporary spec, structure in `spec-template.md` | Deleted at the end of the chain |
| `.claude/tmp/tests.lock` | Hashes of the approved tests (see `.claude/hooks/tdd_lock.py`) | Removed at the end of the chain |
| `tests/…` | Tests of the step | **Stay in the project** |
| `CHANGELOG.md` (project root) | One entry per step, format in `changelog-format.md` | Permanent |
| `.claude/CLAUDE.project.md` | Project parameters (environment, layout, tests, results conventions…) | Permanent |

## Knowledge graph
If graphify is installed, you do not need to update the graph during the chain: a hook updates it automatically every time a subagent finishes (see `CLAUDE.md`, section 5). So when `test-writer` verifies the work, the graph already includes the developer's changes.

## Note on Python commands
In this skill's commands, `python` means the project's Python interpreter. If `python` does not exist (typical on macOS and some Linux distributions), use `python3`.

## Principles
- **Small increments.** Indicative limits per step:
  - at most **3 code files** created or modified (tests excluded);
  - **≤ 200 lines**;
  - **one main behaviour**.
  If the step exceeds them, you propose splitting it.
- **The user does not need to know the implementation.** You decide files and functions. Ask the user only about things with visible effects for them.
- **Requirements belong to the user.** Only what they confirmed, or explicitly delegated to you, goes into the spec.
- **Do not ask what you can read** in the code or in `CLAUDE.project.md`.

## New step or change
The same chain handles two kinds of request:
- **New step (`type: new`):** adds behaviour that does not exist yet.
- **Change (`type: change`):** modifies the behaviour of existing code, typically code produced by a previous step (e.g. "save the results as CSV instead of JSON", "also handle rotated templates").

You recognise the type yourself in Phase 1. For a change, some phases do extra work, marked **For a change:** below. Everything else is identical.

## Procedure

### Phase 0: context and resume
1. **Repository first.** Sync and check the graph as described in `CLAUDE.md`, section 2.1 (`git pull`, then graph status), before planning anything.
2. If `.claude/tmp/spec-in-progress.md` exists, a previous chain was interrupted. Read the `status` field in its front matter and ask with `AskUserQuestion` whether to **resume** from that phase or **discard** it.
   - If the user discards it: delete the spec and run `python .claude/hooks/tdd_lock.py unlock`.
3. `CLAUDE.project.md` is already in your context. Find the files relevant to the step with the graphify graph (see `CLAUDE.md`, section 4) or, if graphify is not installed, with targeted searches. Do not explore the whole codebase.
4. Read only the **first 3 entries** of `CHANGELOG.md`, if present, for context on recent steps. There is no need to read all of it.
5. Read the parameters in `CLAUDE.project.md` (already in your context): environment and run command, layout, tests, results conventions, cluster manager. Determine whether the project is **empty** or whether fields the step needs are missing (language, environment, test framework, folder structure).

### Phase 1: understanding and size
1. Reconstruct the request. If it touches existing code, read it.
   - **Recognise the type** (see "New step or change"): it is a change if the request alters what existing code does, rather than adding something new next to it. Use the request, the recent `CHANGELOG.md` entries and the graph (`graphify query`, `graphify def`) to find the code and the step concerned. If you cannot tell, ask the user. Record it as `type:` in the spec.
   - **For a change:** identify the original step in `CHANGELOG.md`, the code to modify and **who depends on it** (`graphify callers`, `graphify importers`, or targeted searches without graphify). Note any dependent code that the change would break (changed formats, signatures, file names, return values).
2. Draft a technical plan **for yourself**: files, main functions, estimated lines.
   - **Reuse:** before planning new code, look in the project for functions and modules that can be reused or extended, and include them in the plan.
   - **File names:** short and descriptive of the job (e.g. `compute_limit.py`). They must never mention codes or numbers of plan steps, tickets or versions (not `a31.py` nor `a31_compute_limit.py`), unless the user explicitly asks for it. The full naming rules are in `.claude/agents/developer.md`, rule 7.
   - **Command-line scripts:** plan only the parameters essential to the script's job.
   - **Which files:** apply `CLAUDE.md`, section 2.5. Prefer adding the code to an existing file with the same responsibility; plan a new file only for a clearly distinct concept, or when the matching file is already close to about 300 lines (then split it by sub-concept). The same goes for test files: one per code module.
   - **New folders:** if the plan needs a folder that does not exist yet, it must be approved by the user (`CLAUDE.md`, section 2.4): ask in the first round of the interview.
   - **Saved outputs:** list every file the code will write (results, plots, tables). Only what the user needs: see `CLAUDE.md`, section 2.6.
3. If the plan exceeds the limits, propose a sequence of steps (a title and one line each) and ask for confirmation with `AskUserQuestion`. Proceed **only with the first**; the others go under "Out of scope".
   **If the step comes from `.claude/PLAN.md`**, write the split into the plan once the user confirms it: the first part keeps the step's ID, the others become new steps with the next free IDs of the same sub-section, as described in `.claude/skills/plan-project/plan-format.md`.

### Phase 2: interview in the chat
1. Apply `checklist.md` to the request and the plan. Build the queue of points to clarify, each with an impact:
   - **blocking**: tests cannot be written without an answer;
   - **important**: changes the result in realistic cases;
   - **minor**: a detail.
   Include design choices, optimisations to propose and use cases the user did not mention. Sort by impact.
   Always include the **outputs to save**: which results, where, in which format, and what happens if they already exist. Check that nothing needed later is missing (especially intermediate results that are expensive to recompute), and that nothing unnecessary is saved.
2. **For a change**, the first round must clarify:
   - **what changes:** the current behaviour and the new one, with a concrete example;
   - **what must stay identical:** the behaviours the user wants preserved;
   - **dependent code that would break** (from Phase 1), if any. For each, ask with `AskUserQuestion`: **"Adapt it in this step"** / **"Adapt it in a following step"**. Recommend the first, unless the adaptation would push the step over the size limits. If the user chooses a following step, the tests of that dependent code are expected to fail until then: list them in the spec under "Accepted breakages", and add the adaptation step under "Out of scope" as the next step.
3. **Empty project or missing parameters:** in the first round, ask for the missing fields of `CLAUDE.project.md` the step needs (language, environment and run command, test framework and command, folder layout), proposing recommended values. Do not ask again for what `CLAUDE.project.md` already defines: use its results conventions as defaults for the saved outputs.
4. Repeat until the queue is empty:
   - Use `AskUserQuestion`, with **at most 4 questions per round**, grouped by topic.
   - Each question:
     - is understandable on its own;
     - has 2–4 concrete, mutually exclusive options;
     - lists your recommended option first, marked "(recommended)";
     - explains in one line what each option implies.
   - Present edge cases with a concrete example. Propose optimisations as questions, never as done deals.
   - Keep track of **every question and answer**: they feed the spec and the changelog.
   - "You decide" → adopt the recommended option and mark it `(delegated)`.
   - If the user is in a hurry, **minor** points can stay open as non-blocking. **Blocking** points must be resolved.
   - If the step grows beyond the limits, go back to Phase 1.

### Phase 3: temporary spec
1. Write `.claude/tmp/spec-in-progress.md` following `spec-template.md`, with `status: spec-ready`.
2. Check the "Ready for tests" section of `checklist.md`. If doubts arise, go back to Phase 2.
3. Show the user a short summary:
   - what the code will do (**for a change:** what changes and what stays identical);
   - files involved;
   - number of acceptance criteria;
   - **for a change:** dependent code adapted in this step, and accepted breakages, if any.
   Ask for confirmation ("Proceed with the tests" / "I want to change something").

### Phase 4: writing the tests
1. Launch the `test-writer` subagent in **writing mode**, passing it the path of the spec. Do not summarise the spec for it: it must read it itself.
   **For a change**, the spec's `type: change` tells it to also update the existing tests that describe the old behaviour, leaving every other existing test untouched.
2. Check its response:
   - every acceptance criterion is covered;
   - the tests fail for the right reason.
   If something is wrong, send it back with precise instructions.
3. Set `status: tests-written`.

### Phase 5: test review (user)
1. Show the user the list of tests: one or two lines each, in plain language, stating which criterion each covers. This is the same text that will go into the changelog.
   **For a change**, show two separate groups: **modified tests**, each as "old → new" expectation, and **new tests**. Make clear that all other existing tests are unchanged.
2. Ask with `AskUserQuestion`: **"Proceed with the implementation"** / **"Fix the tests"**.
3. If the user asks for fixes:
   - collect what they want to change;
   - if a requirement changes, update the spec and the decision log;
   - relaunch `test-writer` in writing mode with the fixes;
   - go back to step 1.
4. If the user approves:
   - lock **all** the project's tests, not only the step's, so that the developer cannot touch any of them: `python .claude/hooks/tdd_lock.py lock <test folder>` (e.g. `tests`; folders are locked recursively). Add any test file outside that folder to the same command;
   - set `status: tests-approved`.

### Phase 6: implementation
1. Launch the `developer` subagent, passing it the paths of the spec and the test files.
2. If the developer reports that a test is wrong or contradicts the spec:
   - do **not** unlock anything on your own;
   - show the problem to the user and ask how to proceed;
   - if the test must be fixed: unlock, have `test-writer` fix it, have the user re-approve the tests (Phase 5), then lock again.
3. **Plan issues.** If the developer lists `PLAN ISSUES` (file names, file choices or folders of the plan that break the rules), show them to the user with a proposed fix and ask with `AskUserQuestion` ("Accept the fix" / "Keep the plan"). If the fix is accepted, update the spec and relaunch the developer.
4. **Questions for the user.** The developer decides nothing that departs from or goes beyond the spec: it proposes it as a question.
   For each question in its response (blocking ones first):
   - Ask the user with `AskUserQuestion`. The question contains:
     - the context in one line;
     - the proposal;
     - what would change if accepted.
     The options are:
     - **"Accept"**, or "Accept (recommended)" if the developer recommends it;
     - **"Reject"**, or "Reject (recommended)".
     To comment, the user uses the free-text answer.
   - **Comment:** discuss it with the user until it leads to "accept" or "reject", possibly with a modified proposal.
   - **Record the decision** in the spec's decision log, as `D-n` marked "(implementation)". It will go into the Specifications section of the changelog.
   - **If accepted:** update the spec.
     If the proposal changes observable behaviour, new or modified tests are needed:
     - unlock;
     - have `test-writer` update the tests;
     - have the user re-approve them (Phase 5);
     - lock again.
   - **If rejected:** no change.
   Then relaunch `developer` with the list of decisions taken, so it applies them (or, if the outcome was `decision needed`, so it completes the step).
5. Set `status: implemented`.

### Phase 7: verification
1. Run `python .claude/hooks/tdd_lock.py verify`. If it reports modified or deleted tests, verification fails.
2. Launch `test-writer` in **verification mode**, passing it the paths of the spec and the tests and the list of files modified by the developer.
3. If the outcome is **"needs fixes"**:
   - relaunch `developer` with the list of issues;
   - then repeat the verification.
   After **3 rounds** without success, stop and ask the user how to proceed.
4. If the outcome is **"OK"**, set `status: verified`.

**For a change with accepted breakages:** the tests listed under "Accepted breakages" in the spec are expected to fail, and do not make the verification fail. Every other test must pass.

### Phase 8: changelog and clean-up
1. Get the local date and time with `python -c "import datetime; print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))"`.
2. Update `CHANGELOG.md` in the project root, creating it if missing, following `changelog-format.md` **exactly**. The new entry goes **at the top**, below the file header. Take the content from:
   - the spec;
   - the decision log;
   - the list of approved tests;
   - the developer's report.
   **For a change**, use the change entry format of `changelog-format.md`: it refers to the original step and lists modified tests as "old → new".
3. **Files to keep out of git.** If the developer listed `FILES TO KEEP OUT OF GIT`, or you created such files yourself, ask the user as described in `CLAUDE.md`, section 2.7.
4. **Project plan.** If `.claude/PLAN.md` exists:
   - if the step is linked to a plan step (`plan-step:` in the spec), mark it done: `- [x]`, followed by `Done: <date>, CHANGELOG "<entry title>"`;
   - otherwise, ask with `AskUserQuestion` whether to record the step in the plan as a done step, proposing the section it belongs to: **"Add it to the plan"** / **"Leave the plan as it is"**. For a change, the new step describes the change and is placed next to the original one;
   - if accepted breakages require an adaptation step, make sure it is in the plan, as a pending step right after this one.
5. If the spec's "Project setup" section contains parameters that `CLAUDE.project.md` does not have yet, write them into the matching sections of `CLAUDE.project.md` (2 Environment, 4 Project layout, 6 Tests), after asking the user for confirmation.
6. Only **after** the changelog and the plan have been written:
   - run `python .claude/hooks/tdd_lock.py unlock`;
   - delete `.claude/tmp/spec-in-progress.md`.
7. Close with a 2–3 line summary for the user. Then state the next step: the next pending step of `.claude/PLAN.md` whose dependencies are done, with its command (e.g. `/implement-step 2.1.4`), or the next step of the sequence if this step was split. **For a change with accepted breakages**, remind the user which dependent code still has to be adapted, and that the adaptation is the next step.

## Do not
- Write tests or code yourself: those are the subagents' jobs.
- Ask the user about implementation details you can decide yourself.
- Add requirements that were not confirmed.
- Unlock or modify the tests after approval without the user's consent.
- Delete the temporary spec before the changelog has been written.
- Leave scratch files in the project, or create folders the user has not approved.
