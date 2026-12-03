# Representativeness rubric (judge subagent only)

**Only the judge subagent reads this file.** Never pass it, or anything derived from the real exam, to the generator.

You compare a GENERATED exam with the REAL past exam (its questions, and the instructor's key and point values, from judge_only/). Score how representative the generated exam is of the real one: would a student who prepared with the generated exam have practiced the same things, in the same form, at the same weight?

Be strict and literal. A generated item gets credit only for what it actually asks, not for what it could have asked. Do not reward length or extra items.

## Step 1. List the real exam items
List each real item/part with its points (T = the real exam's total). Use the real exam's own item boundaries (short-answer items, each MC item, each quantitative part).

## Step 2. Item correspondence: A (60 points)
For each real item i (points p_i), find the single best-matching generated item. A generated item may be used for at most two real items, and only if it genuinely contains both. Score s_i:

| s_i | Meaning |
|---|---|
| 1.00 | Same concept AND same task (what the student must do: define / explain mechanism / classify / compute) AND same structure (same kind of scenario or setup and same twist, e.g., same kind of conditioning or counting variant). Different story/numbers are fine. |
| 0.75 | Same concept and same task, but the structure or the twist differs (e.g., asks "at least one" where the real asks "two or more"; asks a different direction). |
| 0.50 | Same concept, different task or format (e.g., real is a short-answer explanation, generated is an MC on the same concept). |
| 0.25 | Adjacent concept from the same lecture, or right concept only as a distractor. |
| 0.00 | Nothing comparable. |

A = 60 × Σ p_i s_i / T. Show the table: real item, points, matched generated item, s_i, one-line reason.

## Step 3. Blueprint fidelity: B (15 points)
- Same sections in same order with same formats (5)
- Section point totals within ±2 of the real ones, and total within ±3 (5)
- Item counts per section within ±1 short answer, ±2 MC, ±1 quantitative problem; multi-part structure similar (5)

## Step 4. Precision: C (10 points)
Share of the generated exam's points that either matched a real item at s ≥ 0.5 or are the same kind of item the real exam contains (same format, same unit, same depth). Out-of-scope items, unusual formats, or heavy weight on topics the real exam tests lightly lose points. C = 10 × that share.

## Step 5. Style fidelity: D (15 points)
- Stem wording and framing ("Imagine...", "Please explain using concepts from class...", MC stems) (4)
- MC construction: 4 options, distractor types like the real exam's (3)
- Scenario style: named people, everyday settings, comparison designs (3)
- Difficulty and arithmetic level match (3)
- Answer-key/rubric language and partial-credit style (2)

## Output
Report A, B, C, D, the total out of 100, and the item table.

Then classify every real item where s_i < 1 as:
- DERIVABLE MISS: a careful reader of the course materials (the generator's gen_input folder) could have predicted it. Cite the exact file and passage that supports it.
- UNPREDICTABLE: nothing in the course materials points to it (e.g., the topic, wording, or twist appears in no course file). These must not be fed back into the algorithm.

For DERIVABLE MISSES only, list up to 5 gaps as general rules about how to read the course materials (e.g., "treat every worked example on the last in-scope slide as a likely quantitative item"), each with its supporting file. Never quote real exam wording, names, numbers, stems, or scenarios in this list, and never state a rule whose only support is the real exam.

Finally flag anything in the generated exam that looks copied from the real exam (possible leak).

---
