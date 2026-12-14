# PLAN.md format

The plan lives in `.claude/PLAN.md`. It is an **outline** of the whole project: what has to be built, split into atomic steps, in order. It contains no implementation details: those are decided in the interview of each step, when it is run with `/implement-step`.

## Structure

```markdown
# Project plan

<Goal of the project in 2–4 lines: the problem, what the finished project does, for whom.>

**Out of scope:** <what the project deliberately does not do>

## 1. <Macro component>
<1–2 lines: its purpose and what it delivers to the rest of the project.>

### 1.1 <Sub-component>
- [ ] **1.1.1 <Step title>**: <what the step produces, as a verifiable outcome, 1–2 lines>. Depends on: —
- [ ] **1.1.2 <Step title>**: <...>. Depends on: 1.1.1
- [x] **1.1.3 <Step title>**: <...>. Depends on: 1.1.2. Done: YYYY-MM-DD, CHANGELOG "<entry title>"

## 2. <Macro component>
...
```

## Rules
- **Three levels:** sections (macro components), sub-sections (sub-components), steps. A sub-section may be omitted when a section is small: steps are then numbered `<section>.<n>` (e.g. `3.2`).
- **Step IDs** are stable: once a step exists, its ID never changes, even if steps are added or removed around it. New steps get the next free number in their sub-section. A step split later into smaller ones keeps its ID for the first part and the following free numbers for the others.
- **Each step is atomic**, as defined in the `implement-step` skill: at most about 3 code files and 200 lines, one main behaviour, and an outcome that can be checked by tests.
- **Each step description says what, not how**: the outcome, not algorithms, formats, parameters or file names. At most 2 lines.
- **Dependencies** list the steps that must be done first (`Depends on: 1.1.1, 2.3`), or `—`.
- **Status:** `- [ ]` to do, `- [x]` done. A done step ends with `Done: <date>, CHANGELOG "<entry title>"`. A step that has to be redone or changed is not unchecked: a new step is added for the change.
- **Step IDs and titles never become file names.** Code files are named after what they do (see the developer rules).
- **Notes** for a step (an open question, a constraint to remember in its interview) may follow as a nested item, at most one line: `  - Note: ...`.
