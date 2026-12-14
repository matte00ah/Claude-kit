# Analysis checklist

Used in Phase 2 of `implement-step`, on the user's request and on the technical plan you drafted.
Every unclear item becomes a point in the interview queue.
The technical items are **for you**: turn them into simple questions, and ask only about what you cannot decide yourself without changing the result the user expects.

## 1. Understand the domain
- How would an expert in the field implement it? Which **choices have several reasonable alternatives** (algorithm, method, library, parameters)?
  Example: for template matching, the comparison method, the confidence threshold, scale and rotation, the suppression of overlapping occurrences (NMS).
- Which of these choices **change the result** the user will see? Those must be asked. The others you can decide yourself and record.
- Are there useful **optimisations** to propose (performance, quality, reuse of existing code)?
- Are there **neighbouring use cases** the user will probably want but did not mention? They must be explicitly included or excluded.

## 2. Ambiguities in the text
- **Vague words:** "handle", "support", "appropriate", "possibly", "etc.", "fast", "robust", "correct".
- **Unclear references:** pronouns without a clear referent.
- **Implicit quantifiers:** "the images" (which formats? subfolders too?), "the template" (one or several?).
- **Unstated assumptions:** ordering, uniqueness, always-present values, encoding.
- **Terms with several meanings.** Example: is "position" the corner or the centre? In pixels? As (x, y) or (row, column)?

## 3. Inputs and outputs
- **Where the data come from:**
  - fixed paths or parameters?
  - relative to what?
  - which formats are allowed?
- **Exact output format:**
  - schema;
  - types;
  - ordering;
  - rounding;
  - absolute or relative paths;
  - Windows or Linux separators.
- **If the output already exists:** overwrite, append, or raise an error?
- **Which outputs to save** (`CLAUDE.md`, section 2.6):
  - exactly the results the user needs, and nothing more;
  - is any result needed later missing? In particular, intermediate results that are expensive to recompute;
  - where they go (which folder), with which names, in which format.
- **Arrays, images, tensors:**
  - shape;
  - dtype;
  - value range;
  - channels;
  - axis order;
  - coordinate system.
- **Units of measure.**
- **How the code is used:** importable function, command-line script, or both?

## 4. Edge cases
Check each of these, where relevant:
- empty, missing or `None` input;
- a single element;
- no result found;
- data smaller or larger than expected;
- extreme values, NaN, inf;
- missing, empty, corrupted or unsupported file;
- unrelated files in the folder;
- paths with spaces or non-ASCII characters;
- duplicates and overlaps;
- large volumes relative to memory and time.

For each one the behaviour must be clear: an error (of which type?), the item skipped with a warning, or a default value.

## 5. Scope and size
- Does the plan respect the limits: ≤ 3 files, ≈ ≤ 200 lines, one main behaviour?
- Is it clear what stays out?
- Does the plan follow the file-organisation rules (`CLAUDE.md`, section 2.5): existing files extended where the concept matches, new files only for distinct concepts or to split files that are too large?
- Does the plan need new folders? They must be approved by the user.
- Are there interactions with existing code (callers, shared formats, backward compatibility)?
- Do previous steps in the changelog impose constraints?

## 6. Changes to existing behaviour (only for `type: change`)
- Are the current and the new behaviour both clear, with the same concrete example?
- Is it explicit what must stay identical?
- Which existing tests describe the old behaviour and must change? All the others must stay as they are.
- Who depends on the code being changed (callers, importers, readers of its output files)? Will they break?
- For each piece of dependent code that breaks: adapt it in this step or in a following one? If later, which tests are accepted to fail in the meantime?

## 7. Constraints and testability
- Performance and memory: are limits needed? With a number and reference hardware.
- Dependency restrictions, if any.
- Windows, Linux and macOS compatibility.
- Reproducibility (seeds).
- Dependencies that are hard to use in tests (network, GPU, quantum hardware, large datasets): how are they isolated? Examples: small synthetic data generated in the tests, mocks, "slow" markers.
- For numerical results: what tolerance is acceptable?

## Ready for tests
The temporary spec can be passed to `test-writer` only if:
- [ ] the revised description is consistent with the original request and the decision log;
- [ ] the implementation plan respects the limits;
- [ ] every input and output has a format, types and, where needed, shape, units and range;
- [ ] the saved outputs are listed exhaustively, and the user confirmed them;
- [ ] every choice that changes the result was decided by the user or explicitly delegated;
- [ ] every relevant edge case has a defined behaviour;
- [ ] every acceptance criterion is automatically verifiable, with concrete values and tolerances;
- [ ] there are no contradictions, internally or with the existing code;
- [ ] for a change: current and new behaviour, what stays identical, and the decision on every piece of dependent code are recorded;
- [ ] only non-blocking open questions remain.
