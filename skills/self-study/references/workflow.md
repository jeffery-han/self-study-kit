# Authoring workflow

1. Inventory relevant files under the course's `resources/`. Optional folders include slides, intel-from-internet, official-announcements, group-messages, course-transcripts, official-exercises-homeworks, and textbooks. Missing categories are normal. Preserve input files and classify evidence using the provenance reference.
2. Establish scope from current official materials. Use source topic structure to choose stable section names. Record missing sources and uncertain scope in the notes rather than filling gaps with invented course policy.
3. If `output/quiz-test-prep/weakness-log.json` exists, read it as an agent and map interpretable weak topics to section ordering and emphasis. Absence is normal. If content is malformed or ambiguous, report what cannot be interpreted and continue from verified sources. The CLI does not parse this log and imposes no new log schema.
4. Author `output/self-studying/notes-bank.json`. Choose integer `order` values with relevant weak topics first while preserving needed prerequisites. Write full beginner teaching prose separately from review reminders. Prefer sourced examples/exercises and verify calculations, assumptions, and answers.
5. Validate the bank and build the requested format/mode. The output directory is the bank's own directory; config lives beside it. Check sources and formulas against originals and inspect HTML locally if selected. Deliver the bank plus generated notes; for HTML, include `self-study-assets/`.

Generated notes may be annotated by hand, but those annotations do not update the bank. Rebuilds require `--force` to replace existing outputs. Back up annotations that need to survive an authorized rebuild.
