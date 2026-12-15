# PLAN.md format

`.claude/PLAN.md` has two parts: a short **outline** of all the steps, and a **card** for each step with everything needed to implement it in a single, fresh chat, without asking anything. The implementing agent reads only one card at a time (`python .claude/scripts/plan_step.py show <ID>`), so each card must stand on its own.

## Structure

```markdown
# Project plan

<Goal in 2–4 lines: the problem, what the finished project does, for whom.>

**Out of scope:** <what the project deliberately does not do>

## Outline

### 1. <Macro component>
<1 line: its purpose.>
- [ ] **1.1 <Step title>**: <verifiable outcome, 1 line>. Depends on: —
- [ ] **1.2 <Step title>**: <...>. Depends on: 1.1
- [x] **1.3 <Step title>**: <...>. Depends on: 1.2. Done: YYYY-MM-DD, CHANGELOG "<entry title>"

### 2. <Macro component>
...

## Step details

### 1.1 <Step title>
- **Goal:** <what the step achieves, in plain words, 1–2 lines>
- **Files:** `<path>` (create | extend): `function_name(arg: type, ...) -> type`: <what it does>; ... Tests in `tests/test_<module>.py` (create | extend).
- **Inputs → outputs:** <types, shapes, units, formats, coordinate conventions>
- **Saved outputs:** <path, name, format, columns/fields, behaviour if it exists> | none
- **Edge cases:** <case → behaviour (error type and message, skip with warning, default)>; ...
- **Acceptance criteria:** AC1 <concrete, testable: input → expected output, with values and tolerances>; AC2 ...
- **Constraints:** <libraries allowed or excluded, performance, randomness, heavy jobs> | none
- **Out of scope:** <what this step must not do> | none
- **Decisions:** <choices made with the user, with the reason when not obvious> | none
```

## Rules
- **Step IDs** are stable: `<section>.<n>`, or `<section>.<sub>.<n>` for large sections. Existing IDs never change; new steps get the next free number; a split step keeps its ID for the first part.
- **Atomic:** one main behaviour, at most about 3 code files and 200 lines, verifiable by its acceptance criteria. Bigger → split; too small to be worth its own tests → merge with a neighbour.
- **Cards are precise but short:** concrete names, types, values; no prose, no alternatives left open. A card is complete when a developer who never saw the conversation could implement and test it without asking anything.
- **Names:** files and functions are named after what they do, never after step IDs or titles; reuse and extend existing files and functions (`.claude/CLAUDE.md` 2.5).
- **Dependencies:** `Depends on: 1.1, 2.3` or `Depends on: —`, in the outline line.
- **Status:** `- [ ]` to do, `- [x]` done, marked only by `plan_step.py done`. A done step is never unchecked or edited: a change becomes a new step.
