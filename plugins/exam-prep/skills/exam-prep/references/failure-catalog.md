# Failure catalog

Each of these happened at least once on the first build. Each now has a rule. Check the list before every release.

| What went wrong | Rule now |
|---|---|
| Generated exams leaked real-exam content in four versions | Run a leak auditor on every version (`references/calibration.md`) |
| A numeric size rule was tuned to the real exam | Label any parameter fit to the test exam as in-sample, and prefer held-out validation |
| Later versions overfit and scored lower | Apply the stop rule; adopt the best version, not the latest |
| Many answer keys were the longest option | Run the cue audit before release |
| The in-app Claude diagnostic misdescribed three items | Ground generated text in stored keys and check it |
| A text grader accepted "not flagged" as "flagged" | Test graders on negations and near-misses |
| The shared-option matching drill was "not effective" | Use options per problem, then direct writing on the diagram |
| SVG labels overlapped | Screenshot every figure at both widths |
| Practice was MC-only and built hours before the exam | Start early, space retests over days, and include written and computed practice |
| First-try score could not tell knowing from guessing | Use the confidence rating and the shaky set |
| Retests reused the same story and numbers | Draw retests only from unseen isomorphs |
| She had to leave feedback in chat or artifact comments, and the app had no way to show answers back | Build in-app comments with replies shown under the question (`references/app-spec.md`) |

---
