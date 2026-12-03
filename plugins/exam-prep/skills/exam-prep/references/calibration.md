# Calibrating the prediction algorithm

Run this before writing any predicted exam. The first build was an upper-division behavioral economics course; its numbers are the benchmark below.

The algorithm in `references/algorithm.md` is binding. It was developed over nine blind-tested versions on the first build's Midterm 1. Run its Sections 0 to 10 and 12 for any exam. Also run Section 11 if the exam is multiple choice only.

## What it scored on the first build, so you know where the bar is
Each version was scored by an independent judge with the rubric in `references/judge-rubric.md` (100 points):

| Version | Score |
|---|---|
| v2 | 71.1 |
| v3 | 73.5 |
| v4 | 70.8 |
| v6 | 83.3 (adopted) |
| v7 | 83.6 |
| v8 | 82.0 |
| v9a | 81.4 |
| v9b | 79.3 |

The target was more than 90%. It was **not reached**. Scores plateaued at about 83. The later versions overfit to that one exam and scored lower, so v6 plus the general add-on rules in Section 12 became final. All of these scores are **in-sample**: the algorithm was tuned and judged on the same exam. Treat 83 as an upper bound for a new exam, not a guarantee.

## Calibration protocol for this class (MUST follow)
1. **Folders.**
   - `gen_input_<exam>/`: only the course materials the students had before that exam. No exam, no key.
   - `judge_only/`: the real exam, the instructor's key and the grading rubric. Only the judge agent reads this folder.
2. **Generator agent.** It receives only the algorithm (`references/algorithm.md`) and its `gen_input` folder, in isolation. It writes the full Section 10 output.
3. **Leak auditor agent.** It compares the generated exam against the judge-only files and flags anything copied or too close: wording, names, numbers, scenarios.
   - A "derivable" overlap traces back to the course materials and is allowed.
   - A "leak" cannot be traced back. Replace leaked items with the auditor's replacement text and re-score.
   - In the first build, leaks occurred in v1, v3, v5 and v7.
4. **Judge agent.** It scores with `references/judge-rubric.md`: A 60, B 15, C 10, D 15. It classifies every miss as DERIVABLE or UNPREDICTABLE and writes general rules only from derivable misses. It never quotes the real exam.
5. **Revise and repeat.**
   - Revise the algorithm with the judge's general rules only. Never use real-exam wording, and never tune numeric sizes to the real exam without labeling it.
   - Re-run the generator from scratch on every version.
6. **Stop rule.**
   - Stop when the score reaches 90 or more.
   - Also stop when three consecutive revisions fail to improve on the best score by at least 1 point.
   - Adopt the best version and report the plateau honestly.
7. **Held-out validation (do this if there is more than one past exam).** Tune on one exam, then score the frozen algorithm once on another real exam it never saw. Report both numbers. The held-out score is the one that predicts the final.
8. **Retro check.** If practice questions were made for an earlier exam in this class, score how well they covered the real exam with the same rubric, and report it.

## Applying it to the final
- Inputs: all course materials, all past exams with keys and rubrics, and the error profile.
- **Past exams are T1 sources for format and style.** Do not reuse a past exam's items as final-exam predictions. Write isomorphs with new stories and numbers.
- If midterms tested part of the course in only one format (for example, a multiple-choice-only Midterm 2), give that material written and quantitative items on the final too. A cumulative final usually uses the richest past format for all units.
- Size the predicted final with the Section 4 time rule for the final's length.

---
