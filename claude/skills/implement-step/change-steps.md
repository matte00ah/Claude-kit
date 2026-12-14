# implement-step: extra work for `type: change`

Read only when the step changes the behaviour of existing code (e.g. "save as CSV instead of JSON"). Everything not listed here is identical to a new step.

- **Phase 1:** find the original step in `CHANGELOG.md`, the code to modify and **who depends on it** (`graphify callers`, `graphify importers`, or targeted searches). Note dependent code the change would break (formats, signatures, file names, return values).
- **Phase 2, first round:** clarify
  - **what changes:** current and new behaviour, with the same concrete example;
  - **what must stay identical;**
  - **each piece of dependent code that breaks:** "Adapt it in this step" (recommended, unless it pushes the step over the limits) / "Adapt it in a following step". A following step → its failing tests go under "Accepted breakages" in the spec and the adaptation step under "Out of scope", as the next step.
- **Phase 3 summary:** also what stays identical, dependent code adapted now, accepted breakages.
- **Phase 4:** `type: change` tells `test-writer` to update the tests of the old behaviour and leave every other test untouched.
- **Phase 5:** show two groups: **modified tests** ("old → new" expectation) and **new tests**; state that all other tests are unchanged.
- **Phase 7:** tests under "Accepted breakages" may fail; every other test must pass.
- **Phase 8:** use the change entry format of `changelog-format.md`. If the step is added to the plan, place it next to the original. If breakages need an adaptation step, make sure it is in the plan right after this one, and remind the user it is the next step.
