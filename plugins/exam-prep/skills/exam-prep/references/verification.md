# Verification gates

Every gate passes before she sees anything, and again before every republish.

1. **Blind key check.** A separate agent solves every item without seeing the key, using only the course materials. It logs disagreements with severity and a proposed fix. You fix each one or justify it in writing.
2. **Arithmetic check.** Recompute every number in code. Check that rubric points sum to item points.
3. **Cue audit.** Measure option lengths, letter distribution and grammatical agreement. Flag any key more than 20% longer than the longest distractor.
4. **Scope audit.** Check every item against the scope and Excluded list.
5. **Leak audit.** If the class allows posting past exams to students, check that no predicted item copies a past exam.
6. **Text check.** Check every explanation and every Claude-generated sentence the app will show against the key for factual errors.
7. **App check:** the App testing section of `references/app-spec.md`.

Write results to a check file per set (for example `key_check.json`) and keep them.

---

## Scripts that enforce the mechanical checks
- `python scripts/exambank.py check items.json --config config.json --learn learn.json`: schema, duplicate ids, topics, rubric sums, MC length cues, answer-letter balance, isomorph groups with no unseen retest, Learn grid shape and the Bayes answer of every tree drill. Add `--strict` before release.
- `python scripts/exambank.py build ...` refuses to build a bank that fails the check.
- `python scripts/examtest.py app.html --shots shots/`: the browser test in `references/app-spec.md` (App testing). It stubs the artifact runtime so saving, syncing, grading and comments run as they will once published.
The blind key check, the scope audit, the leak audit and the text check are agent work: run them as separate subagents and keep their output files.
