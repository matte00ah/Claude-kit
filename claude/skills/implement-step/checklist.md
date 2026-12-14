# Analysis checklist

Used in Phase 2 on the request and your technical plan. Every unclear item becomes an interview point. Technical items are **for you**: ask the user only, in simple words, what you cannot decide without changing the result they expect.

## 1. Domain
- Which choices have several reasonable alternatives (algorithm, method, library, parameters)? E.g. template matching: comparison method, threshold, scale/rotation, suppression of overlaps (NMS). Ask those that change the result; decide and record the others.
- Useful optimisations to propose? Neighbouring use cases to include or exclude explicitly?

## 2. Ambiguities
Vague words ("handle", "support", "fast", "robust", "etc."); unclear references; implicit quantifiers ("the images": which formats, subfolders?); unstated assumptions (ordering, uniqueness, encoding); terms with several meanings ("position": corner or centre, pixels, (x, y) or (row, col)?).

## 3. Inputs and outputs
- Input sources: fixed paths or parameters, relative to what, which formats.
- Output format: schema, types, ordering, rounding, absolute/relative paths, separators.
- **Saved outputs** (`CLAUDE.md` 2.6): exactly what the user needs; nothing needed later missing (expensive intermediates); folder, names, format; if the file exists: overwrite, skip or error.
- Arrays/images/tensors: shape, dtype, range, channels, axis order, coordinate system. Units.
- Use: importable function, CLI script, or both?

## 4. Edge cases (where relevant, each with a defined behaviour: error type, skip with warning, or default)
Empty/missing/`None` input; single element; nothing found; data smaller or larger than expected; extreme values, NaN, inf; missing, empty, corrupted or unsupported file; unrelated files in a folder; paths with spaces or non-ASCII; duplicates and overlaps; volumes large for memory or time.

## 5. Scope and size
Limits respected (≤ 3 files, ≈ ≤ 200 lines, one behaviour)? Out of scope clear? File organisation (`CLAUDE.md` 2.5) and new folders approved? Interactions with existing code and constraints from earlier steps?

## 6. Changes (only `type: change`)
Current and new behaviour with the same example; what stays identical; which tests change (all others stay); who depends on the changed code and whether it breaks; for each break: adapt now or later (and which tests may fail meanwhile).

## 7. Constraints and testability
Performance/memory limits (number + reference hardware); dependency restrictions; Windows/Linux/macOS; reproducibility (seeds); isolating hard dependencies (network, GPU, quantum hardware, big data) with synthetic data, mocks or "slow" markers; numerical tolerances.

## Ready for tests
- [ ] revised description consistent with the request and decision log;
- [ ] plan within the limits;
- [ ] every input/output has format, types and, where needed, shape, units, range;
- [ ] saved outputs listed exhaustively and confirmed by the user;
- [ ] every result-changing choice decided by the user or explicitly delegated;
- [ ] every relevant edge case has a behaviour;
- [ ] every acceptance criterion automatically verifiable, with concrete values and tolerances;
- [ ] no contradictions, internally or with existing code;
- [ ] for a change: current/new behaviour, what stays identical, decision on each dependent piece;
- [ ] only non-blocking open questions remain.
