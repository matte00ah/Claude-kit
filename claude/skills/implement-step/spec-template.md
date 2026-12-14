---
title: <short title of the step>
type: new          # new | change
plan-step:         # step ID in .claude/PLAN.md, if any
status: spec-ready   # spec-ready | tests-written | tests-approved | implemented | verified
created: YYYY-MM-DD HH:MM
---

<!--
TEMPORARY spec: written by the main agent after the interview and deleted at the end of the chain.
Readers: the test-writer and developer subagents. It must let them work without any assumption.
-->

# <title>

## 1. Original request
<!-- The user's description, verbatim. -->

## Change (only for `type: change`)
- **Original step:** <title and date of the CHANGELOG.md entry>
- **Current behaviour:** <what the code does now, with an example>
- **New behaviour:** <what it must do after the change, with the same example>
- **Must stay identical:** <behaviours to preserve>
- **Dependent code:**
| Code (file, function) | How the change affects it | Decision (adapt in this step / following step) |
|---|---|---|

**Accepted breakages** (tests of dependent code that may fail until the following step adapts it):
<!-- test file::test name, or "none" -->

## 2. Revised description
<!-- The request rewritten clearly and completely, including every decision from the interview. -->

## 3. Project setup
<!-- Only the parameters that were missing from CLAUDE.project.md and were agreed in the interview: language and version, environment and run command, test framework and command, folder layout. Otherwise write "as in CLAUDE.project.md". -->

## 4. Implementation plan
| File | Action (create/modify) | Content or change |
|---|---|---|

**Planned test files:**

**Out of scope:**

## 5. Interface
<!--
For each public function, class or script:
- full signature with types;
- parameters: defaults, units, allowed values;
- arrays/images: shape, dtype, value range, axis order, coordinate system;
- return value;
- side effects.
For scripts: command-line arguments and exit codes.
-->

## 6. Data formats and saved outputs
<!-- Exact structure of inputs and outputs (JSON schema, CSV...), with an example. -->

**Saved outputs** (the code writes these files and nothing else):
| File | Location | Format | Content | If it already exists |
|---|---|---|---|---|

## 7. Behaviour
<!-- Normal case step by step, with the agreed algorithmic choices and parameters. -->

## 8. Edge cases and errors
| Situation | Expected behaviour |
|---|---|

## 9. Acceptance criteria
<!--
AC-n: Given <situation>, when <action>, then <verifiable result>.
Concrete values; tolerances for floats. Every behaviour in sections 7 and 8 is covered.
-->

## 10. Non-functional constraints
<!-- Performance, memory, reproducibility, allowed dependencies, Windows/Linux/macOS compatibility. -->

## 11. Testability
<!-- How hard dependencies are isolated: small synthetic data generated in the tests, mocks, "slow" markers. -->

## 12. Non-blocking open questions

## 13. Decision log
<!-- D-n: question → answer. "(delegated)" if the user let the agent decide; "(implementation)" if it came up during Phase 6. -->
