# Interactive lesson pages

Rules for any learner-facing HTML lesson page built from a notes bank, including custom builders outside the CLI. Each rule records a failure a learner reported on a shipped page.

## Teaching text, not a source dump

- Do not print `content`, `examples` or `exercises` verbatim into the lesson, even inside a collapsed block. Learners read it as unprocessed slide text. Author the lesson itself.
- Build each module from numbered parts in source order. Within a part, use short paragraphs: motivation, then definition, then intuition, then a worked example, then a pitfall. Introduce each symbol before its first use.
- Turn slide lists into explanation around one organising idea. For example, sort sensor families into "rate sensors integrate and drift" versus "absolute references correct them" instead of listing one slide per family.
- Collapse each slide conflict (wording that differs between pages, a label the lecturer overrode) into one short pitfall or exam-tip callout that states the answer to give. Do not narrate page-by-page.
- Keep process labels out of learner text: `generated`, `historical`, "agent-derived", "checked with sympy", "machine transcript". Keep provenance in the bank's `source_locator` and in the course manifest. Tell the learner only what affects trust, such as "supplementary example" or "the slide only poses this question".
- Put each worked example inline where it is needed, as its own visually distinct block. State the complete **Question** before the **Solution**; never open with an unmotivated substitution.
- Never open a topic with a formula box. Fixed order: (1) the exam-style question the formula answers, in full, with its citation; (2) a symbol table (symbol, meaning, value in that question); (3) the picture or timeline, as a table; (4) the base equation; (5) each derived result built from it, with why.
- Keep every check block self-contained: restate the given values (and redraw any grid, tableau or matrix it builds on) inside the block. Before handing over, grep checks for "same as", "above", "worked example", "previous" and fix each.
- Print the formulas each question needs beside it, including formulas the exam supplies on a formula sheet, badged "provided" or "memorise".

## Show every process as tables

- A procedure written as a paragraph cannot be followed. Define the working objects with one small table (what a row, a column and an entry mean), then lay out each worked example as one table per stage, each headed with what that stage does.
- Highlight the deciding entry in each table (pivot, chosen branch, winner); keep prose to the reason for each step. The checker recomputes every number in every table.

## Depth follows the assessment scope

- Sort each part by what the assessment tests, not by how much the slides say. Teach at full depth, with every step and a real check: the lecturer's named key points, examinable derivations, and definitions that true/false items can test. Cut to a short gist and one concept check: background, hardware specifications, and slides the lecturer called "not tested".
- Mark every part with a visible depth badge (for example "Quiz focus" or "Idea only") and explain the badges once at the top.
- Do not drill arithmetic the assessment cannot ask for, such as log or picosecond calculations in a no-calculator quiz. Keep needed reference formulas in a collapsed "reference" block. Do not use folding to hide over-long text: if a part is background, rewrite it short.
- When a check is removed or replaced, give the new check a new legend. Saved progress is keyed by legend, so reusing one would mark the new check as already done.

## Exercises that teach

- End every named part with a check that gives immediate feedback. If the page claims this, count the parts to confirm it.
- Match the real assessment's format and difficulty. Read the quiz intel first. Prefer:
  - multi-step hand calculations with numbers that work without a calculator;
  - True/False items built on real misconceptions, whose feedback gives the one-line reason;
  - for each examinable derivation, "predict the next move" step reveals plus a self-marked derivation with a model answer.
- Avoid one-step recall such as "V(3X) = ?".
- Never print an answer directly after its question. Hide solutions behind a reveal shown after the attempt.
- Give every distractor feedback that names the specific misconception it represents.
- Numeric inputs must accept fractions such as `4/3`. Do not set `inputmode="decimal"`, because the iOS keyboard then has no `/` key.
- Compute every numeric answer independently in the page's checker script, so a wrong key fails the build. Recompute every new worked number exactly with fractions or sympy before publishing.

## Progress must survive a refresh

- Save each answered check in `localStorage` and restore it on load. Without this, a refresh wipes the learner's work.
- Key each check by a stable identity, such as section id plus legend, not by position. Assert in the checker that these keys are unique.
- Restore by replaying saved answers through the existing handlers, so feedback and tallies rebuild in one code path.
- Wrap every storage call in try/catch. The page must still work when storage is blocked.
- Provide a visible "Reset my answers" control.
- Test it in a real browser: answer, reload, confirm the state came back; reset, confirm it cleared.

## Rewrites keep coverage

- Before rewriting a lesson, record the set of cited source pages. Afterwards, list every page that lost its citation and either cite it again or confirm it holds no teachable content (references, history, title slides).

## Rendering traps

- KaTeX does not render inside attributes such as `data-feedback`. Use Unicode math there.
- If a build step splits HTML with a tag regex, keep raw `<` and `>` out of attribute values and math. Write `\lt`, `\gt` or entities instead.
- Show matrices as display math. Inline matrices break their lines badly.
- Break multi-part display equations with `\begin{aligned} … \end{aligned}` instead of one long scrolling line.
- Do not put display maths mid-sentence where trailing punctuation orphans onto its own line: finish the lead-in sentence with a colon, then the display block.
- Before handing off, open the page and confirm three things: no KaTeX errors, no horizontal overflow at phone width, and every interactive check accepts its key and rejects a wrong value.
