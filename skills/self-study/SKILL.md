---
name: self-study
description: Distill local course materials into source-grounded beginner notes and a concise review page. Use for authoring or rebuilding a notes bank in Markdown or offline HTML with formulas; scope is notes distillation, not spaced repetition or study scheduling.
---

# Self-study

Use one `output/self-studying/notes-bank.json` per course as the source for both reading modes. Preserve supplied resources and existing annotations.

1. Read the course's contributor instructions and scope/coverage manifest. Follow [references/workflow.md](references/workflow.md) to inspect resources and optionally use the quiz pack's weakness log.
2. Read [references/provenance.md](references/provenance.md) before selecting examples or exercises. The rules are self-contained; no other pack is required.
3. Initialize the output directory with `python3 <skill-dir>/scripts/self_study_cli.py init output/self-studying --course "<course name>"`. Resolve `<skill-dir>` relative to this file. Existing bank content is preserved. Initial non-interactive format is Markdown; `configure` changes format when run interactively.
4. Author the bank using [references/schema.md](references/schema.md). Teach notation, assumptions, reasoning, and worked examples in `content`; write `summary` for refreshing already-learned material. Check derivations and answers against sources or an independent calculation. Record uncertainty where evidence cannot resolve it.
   For any interactive HTML lesson page, built by the CLI or by a course-specific builder, follow [references/interactive-lessons.md](references/interactive-lessons.md): authored lessons rather than dumped bank text, a check ending every part at real-assessment difficulty, independently verified answers, and progress that survives a refresh.
5. Validate, then build the requested mode (default `both`). Inspect content, source labels, math, and rendered layout before handing it off. A passing schema check establishes structure, not factual correctness.

```bash
python3 <skill-dir>/scripts/self_study_cli.py validate-bank output/self-studying/notes-bank.json
python3 <skill-dir>/scripts/self_study_cli.py build output/self-studying/notes-bank.json --mode both
```

If output exists, report the exact conflicting files and the overwrite command. Use `--force` when replacement is authorized by the user; handwritten changes in generated files will be replaced and are not merged into the bank. Sharing HTML requires its sibling `self-study-assets/` directory.
