---
name: exam-prep
description: Build a complete exam-prep system for one class from its course materials. It calibrates a blind-tested exam-prediction algorithm on the class's real past exams, writes a verified question bank (multiple choice, rubric-graded short answer, multi-part quantitative), and ships an installable practice app. The app has Claude and self grading, confidence ratings, cross-out, Learn lessons built from every miss, comments to Claude, and progress that syncs across devices and survives updates. Use when a student asks to prepare for a midterm or final, predict an exam, build practice questions or a study app for a class, or fix and explain questions in an app this skill built.
---

# Exam prep

This skill turns one class's materials into the exam the instructor is most likely to give, then a practice system that teaches until the student gets it right on the first try. It was built and blind-tested on an upper-division economics course. Every rule here came from something that worked there or from something that went wrong.

Read this file, then each reference file as its phase starts. Rules marked **MUST** are hard constraints. If a rule conflicts with your judgment, follow the rule and say so in your report. If it conflicts with an explicit instruction from the student, the student wins.

## Hard rules

1. **MUST use only this class's materials:** slides, transcripts, TA notes, problem sets and solutions, quizzes, announcements, syllabus, past exams and keys, and the assigned textbook. No web search, no outside knowledge. Use the instructor's own terms and classification; where the textbook disagrees, the instructor wins.
2. **MUST keep every answer key correct.** Recompute every number in code, and have a blind solver re-derive every key. A wrong key teaches the wrong thing with confidence.
3. **MUST keep the prediction test blind.** The generator subagent never sees the real exam, its key, its rubric or anything derived from them. Only the judge reads `references/judge-rubric.md` and the `judge_only/` folder.
4. **MUST NOT tune on misses the materials could not predict.** Only derivable misses change the algorithm.
5. **MUST report results honestly:** the exact score, whether it was in-sample or held-out, and whether the 90% target was reached.
6. **MUST check all Claude-written text** (explanations, feedback, diagnostics, grading, cheat sheets) against the stored keys before she sees it.
7. **MUST NOT leak answer cues.** The key is never the longest option by a clear margin, letters are balanced, and there are no grammatical tells. `scripts/exambank.py check` enforces the mechanical part.
8. **MUST have her produce, not just recognize,** wherever the exam asks for production: if the exam has written or computed answers, so does the practice.
9. **MUST save her progress across devices, sessions and app updates.** An update never resets progress.
10. **MUST publish one app and keep republishing that same app.** She installs it once on her phone and laptop, and every fix reaches both.
11. **MUST work autonomously.** Proceed on every reversible step. Ask only for what only she can give (missing materials, an announcement, graded exams), say exactly what you need, then stop. Never end a turn on a plan or a promise.

Write everything the student reads in the style in `references/student-profile.md`.

## Workflow

Track these phases in the task list. Do not start a phase until the previous phase's gate passes.

### Phase 0. Intake
1. Find the materials in the Project and in any connected folder (often `School/<class>` in iCloud). Convert each PDF to one text file (`pdftotext -layout`; OCR scanned pages).
2. Record the exam parameters with their sources: date, time, length, scope, format, total points, the dropped-exam policy, and the calculator and notes rules. Announcement first, then the student, then past exams.
3. Build her **error profile** from graded exams, quizzes and problem sets. Tag every lost point by topic, task (define, explain, classify, compute, set up) and cause (slip, missing knowledge, misconception, setup failure).
4. Ask once for any missing announcement or graded exam, and keep working.

**Gate:** a parameters table with a source for every value, and an error profile.

### Phase 1. Calibrate the prediction algorithm
Follow `references/calibration.md` exactly. The generator subagent gets only `references/algorithm.md` and a `gen_input/` folder. The leak auditor and the judge get the `judge_only/` folder, and the judge scores with `references/judge-rubric.md`. Revise from derivable misses only, stop at 90 or after three versions with no gain of at least 1 point, and validate on a held-out exam when the class has two.

**Gate:** a calibration table (each version's score, leaks found, stop reason, held-out score or "none available").

### Phase 2. Write the question bank
Run the adopted algorithm on the whole exam scope, then build every set in `references/question-bank.md`. That covers the predicted exam in order, targeted practice weighted to the error profile, theory and definitions, isomorph retests, and Learn sets. Give every predicted and targeted item a `lesson`.

**Gate:** `python scripts/exambank.py check items.json --config config.json --learn learn.json --strict` reports zero errors.

### Phase 3. Verify
Run every gate in `references/verification.md`: blind key solver, arithmetic, cue audit, scope audit, leak audit and text check. Use a separate subagent for each judgment check, and keep the check files.

**Gate:** every disagreement is fixed or justified in writing.

### Phase 4. Build and test the app
Start from `assets/app_template.html`. Do not rewrite it. Fill `config.json` and build:

```bash
python scripts/exambank.py build --config config.json --items items.json --learn learn.json --out app.html
python scripts/examtest.py app.html --shots shots/
```

Then look at both screenshots. Everything the app must do, and the data paths it uses, are in `references/app-spec.md`. Publish it as one artifact with the `db`, `user` and `sample` capabilities, and give her the confirmed install steps for her phone and laptop.

**Gate:** `examtest` reports 0 failures, both screenshots look right, and the published link opens.

### Phase 5. Teach
Build the theory framework page, the one-page cheat sheet and the Learn sets in `references/teaching.md`. When a confusion repeats, add a Learn set; don't only answer in chat.

### Phase 6. Ongoing loop (every session)
1. Read her attempts and comments from the db (`db_get` on `data/users/<uid>/<dbKey>` and `<dbKey>_comments`).
2. Answer every comment as `references/app-spec.md` describes: fix the item, or explain it in chat and write the explanation back under the question.
3. Run the remediation loop in `references/teaching.md` on every topic she missed. Add isomorph retests where a group has none left unseen.
4. Republish the same artifact. Before every republish, load the new build with her saved data and confirm nothing reset.

## Subagents

| Role | Sees | Never sees |
|---|---|---|
| Generator | `references/algorithm.md`, `gen_input/` | `judge_only/`, the rubric, earlier judge reports |
| Leak auditor | generated exam, `judge_only/` | nothing else needed |
| Judge | generated exam, `judge_only/`, `references/judge-rubric.md` | the generator's notes, except to trace sources |
| Blind solver | items without keys, course materials | the keys |
| Text checker | Claude-written text, stored keys | nothing else needed |

## Report to the student
Keep it short, in bullets:
- The calibration score, and whether it is in-sample or held-out.
- What the predicted exam covers.
- The app link and the install steps.
- Her three weakest areas, each with the first item to do.
- Any input still missing.
- Any comments you fixed or answered.

Before every release, check `references/failure-catalog.md`. Each row there happened once and must not happen again.
