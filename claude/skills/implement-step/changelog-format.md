# CHANGELOG.md format

The file lives in the **project root** and there is only one.
Each step completed with `implement-step` adds an entry **at the top**, right below the header.
Existing entries are never modified.

## File header (only when creating the file)

```markdown
# Changelog

Log of the steps implemented with the implement-step chain (most recent first).
```

## Entry structure

```markdown
## <Short title of the step> (YYYY-MM-DD HH:MM)

- **Plan step**: <step ID in .claude/PLAN.md; omit this line if the step is not in the plan>
- **Specifications**: <very short summary of the user's request, 1–2 lines>
  - <question> → <answer>
  - <question> → <answer> (delegated)
- **Tests**
  - `<test_file>::<test_name>`: <what it checks>
- **Code**
  - `<path/script.py>` (created | modified)
    - `<function>()`: <created | modified>, <what it does or what changes>
```

## Change entries
When the step changes existing behaviour (`type: change` in the spec), the entry differs in three points:

```markdown
## Change: <short title of the change> (YYYY-MM-DD HH:MM)

- **Changes**: <title of the original step> (<its date>)
- **Specifications**: <what changed and what stays identical, 1–2 lines>
  - <question> → <answer>
- **Tests**
  - modified `<test_file>::<test_name>`: <old expectation> → <new expectation>
  - new `<test_file>::<test_name>`: <what it checks>
- **Code**
  - `<path/script.py>` (modified)
    - `<function>()`: modified, <what changes>
- **Pending**: <dependent code left to adapt in the next step, or omit this line>
```

The original step's entry is never edited: the change entry refers to it.

## Rules
- **Title:** a few words summarising the step, with the date and time the chain ended in parentheses.
- **Specifications:**
  - one item for **every** question asked to the user: those from the interview, those about the tests (Phase 5) and those that came up during implementation (Phase 6, marked `(implementation)`);
  - question and answer summarised, **at most 2 lines** per item in total;
  - decisions delegated to the agent are marked `(delegated)`.
- **Tests:** one item per approved test, **at most 2 lines**, in plain language.
- **Code:**
  - one item per script created or modified, with its path relative to the root;
  - under each script, one item per function or class created or modified, with a short explanation (at most 2 lines).
- No code blocks, no unnecessary detail: it is a log meant for quick reference.

## Example

```markdown
## Template matching on an image folder (2026-12-11 15:42)

- **Specifications**: find the occurrences of a template in every image of a folder and save them to a JSON file with position, confidence and count.
  - Position: top-left corner or centre? → Centre, as (x, y) in pixels.
  - Minimum confidence threshold? → 0.8, configurable via parameter.
  - Overlapping occurrences? → Merged with NMS, IoU 0.5 (delegated).
  - Images with no occurrences? → Included with `count: 0` and an empty list.
  - Image smaller than the template? → Skipped with a warning in the log.
- **Tests**
  - `tests/test_matching.py::test_single_occurrence`: a template placed in a synthetic image is found at the expected centre.
  - `tests/test_matching.py::test_no_occurrence`: an image without the template yields `count: 0`.
  - `tests/test_matching.py::test_small_image`: an image smaller than the template is skipped with a warning.
- **Code**
  - `src/match_templates.py` (created)
    - `find_occurrences()`: created, searches the template in one image and returns centres and confidence after NMS.
    - `match_folder()`: created, applies the search to every image and writes the JSON file.
```
