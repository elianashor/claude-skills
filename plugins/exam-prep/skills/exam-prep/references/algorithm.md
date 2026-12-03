# Exam prediction algorithm (v6 plus add-ons)

Binding. Give this file, and only this file plus the course materials, to the generator subagent. It was blind-tested in nine versions on a real midterm; see `references/calibration.md` for scores.

> Notes for this class: "she" in this appendix means the instructor; read it as "the instructor". The examples (axioms, value functions, menus, defaults, probability counts) come from the first build and show how each rule works. Apply the same rule to this class's own concepts, and never import the first build content.

Purpose: given the course materials a student has before an exam, write the exam this instructor is most likely to give: same sections, points, topics, question types, wording style and twists, with an answer key and a source trace.

You will be given a folder of course materials (text extracted from PDFs) and nothing else. Use ONLY that folder. Do not use web search, memory, past conversations, project documents, or any other files.


### 0. Inputs and parameters

Read these first and record them in a "Parameters" block at the top of your work file:

| Parameter | Where it comes from |
|---|---|
| Scope boundary (first and last lecture/slide) | The instructor's exam announcement. If an announcement and a TA slide disagree, the instructor wins. |
| Format (short answer / multiple choice / quantitative / mix) | The exam announcement. |
| Length and time | Announcement and syllabus (exam length in minutes). |
| Total points | Practice exam or past exam if given; otherwise use the rule in Section 4. |
| Practice exam available? | Yes/No. Changes the weights in Section 3. |


### 1. Source inventory and authority ranking

List every file and assign it a tier. Higher tiers are more likely to become exam questions and decide conflicts.

| Tier | Source | What it predicts |
|---|---|---|
| T1 | Instructor exam signals: scope/format announcement; practice exam and its key; any transcript line where the instructor says what she will or won't ask ("a type of question I will ask", "I won't ask the mathematical piece", "I expect you to be able to do...") | Section structure, required items, banned items |
| T2 | Problem sets with solutions; quizzes with solutions | Exact question structures, numbers style, answer-key wording, MC option style |
| T3 | Lecture slides: definitions, worked numeric examples, lists of real-world examples, polls, "lessons learned"/summary slides | Which concepts are tested; scenario material for short answers |
| T4 | Lecture transcripts | Emphasis, repeated examples, the instructor's words for concepts, what she expects at what depth |
| T5 | TA discussion notes | Only reinforces T1–T4; never the sole source of a question type |
| T6 | Readings | Rarely tested; only if a slide or transcript points to them |

Rules:
- Search every transcript for expectation statements. Grep for: "exam", "midterm", "ask", "expect you", "type of question", "won't", "game", "on the test", "you should be able". Copy each hit with its line into a "Signals" list. Each signal is binding: a "type of question I will ask" becomes an item; "I won't ask X" removes X.
- Record the instructor's preferred labels for each concept (e.g., which axiom she says a bias violates). Use her classification, not a textbook's, in keys and distractors.


### 2. Scope lock

- Cut everything after the boundary slide. Topics on later slides of the same lecture are out, even if a problem set covers them (a problem set question beyond the boundary is excluded).
- Topics listed on a slide as "skipped" are out.
- Keep a short "Excluded" list so you never write an item on it.


### 3. Concept map and assessment footprint

For each in-scope lecture, list:
1. Named concepts and definitions (exact slide wording).
2. Formulas and procedures (how to compute).
3. Worked numeric examples (with the numbers).
4. Lists of real-world examples on slides (each list item is a ready-made short-answer scenario).
5. Polls and in-class demos.
6. Entries on summary slides ("lessons learned", "how do we explain these anomalies").

Then give each concept a footprint score:
- +3 if it appears in the practice exam
- +3 if a transcript signal names it
- +2 if it is a problem-set question
- +2 if it is a quiz question
- +1 for each lecture slide that defines or works it
- +1 if it is on a summary slide

Higher footprint = more points on the exam. Every summary-slide entry must get at least one item. A concept with footprint 0–1 gets at most a 1-point MC item.


### 4. Blueprint (sections and points)

1. If a practice exam exists, copy its section structure (section names, order, formats). Expect the same sections; since the practice set is shorter than the exam time allows, expect more items per section.
2. If no practice exam exists, use the announced format. For a mixed format use three sections in this order: Short Answer, Multiple Choice, Quantitative.
3. Total points: use the announced or practice-exam total if one is stated. Otherwise size the exam for a typical (median) student, not a fast or well-prepared one, since in-class exams are designed so most students finish with time to spare: allow about 5 minutes per written explanation, about 2 minutes per MC item, and about 4 minutes per quantitative part including shown work. Record these assumptions in Parameters and size the exam so it fits in about 75–85% of the announced time. If the exam does not fit, cut the lowest-footprint items first. Then:
   - Quantitative problems: the practice exam's quantitative problem(s), plus one problem for each transcript signal of the form "I expect you to be able to do [a computation]". A numerical skill with neither goes into MC or a short answer, not a quantitative problem.
   - Item points follow from the rubric split in Section 8, not from a target total: a short answer is worth 1 point per element the key requires (naming the concept = 1, explaining the mechanism = 1, each further required reason or concept = 1); a computation part is worth 1 point for setup + 1 for the answer, plus 1 for each additional probability or value the student must compute on the way.
   - Record the time assumptions and the resulting total in Parameters.
4. Allocation for a mixed format: give each section points in proportion to the total footprint (Section 3) of the concepts it will test, then adjust so that:
   - Short-answer items are worth what the rubric split gives (usually 2–4 points). Each is ONE open prompt that makes the student identify and explain the concept (as the practice exam's short answers do). Do not carry over problem-set sub-parts that name the concept for the student. The only allowed sub-part is a 1-point follow-up asking for a single directional fact that a solution or key states (which is larger, which group is higher). Never give that direction away in the stem: no numbers or wording that reveal it. If a practice-exam short answer is abstract (no scenario), keep it abstract.
   - MC items are worth 1 point each, 4 options (a–d).
   - Quantitative problems are multi-part, with harder parts worth more points.
5. Every section header states the section points; every item shows its points in parentheses.


### 5. Item selection (WHAT gets asked)

Fill the blueprint in this priority order. Stop adding when the section's points are used.

1. **Practice exam items → isomorphs.** Each practice exam item becomes one exam item of the same format and structure, with a new context and 1–2 twists (Section 6, T5). The biggest practice quantitative problem becomes the biggest exam quantitative problem.
2. **Transcript "I will ask" signals → required items** in the format the instructor described.
3. **Problem-set questions → near-isomorphs.** Each in-scope problem set question is a candidate. The definitional ones about the model's core assumptions ("what does X require in general", "why is X important") become the highest-point short answer, keyed in the solution's own words, even when a quiz already tested the same concepts as MC (then the quiz concept gets no separate MC). Numerical and case-based ones are reused with new parameters and a new story, keeping the source's format (tables stay tables, multi-part stays multi-part).
4. **Quiz questions → concept reappears**, usually as an MC item that classifies or identifies (not the same wording).
5. **In-class examples beat problem-set stories.** If the instructor says exam items will be examples done in class, or flags a lecture example as important, use that example's own setup (the slide's table, numbers, and the perspective she used, e.g., the decision-maker's side) and ask it in the format the practice exam uses. When a lecture example and a problem set cover the same concept, take the setup from the lecture and the question style from the practice exam. Keep the example's original design: for menu effects, the same respondents before and after the change; for defaults, two people who differ only in their default status. Leave the verdict to the student (ask whether the behavior is consistent with rational choice and why), never state it in the stem. A topic she tells an extended in-class story about gets a short-answer explanation item, even if the practice exam tested it as MC.
6. **Slide example lists → scenario short answers.** Take an example the slide lists but that no problem set already worked (e.g., a policy or everyday setting named in a bullet). Open with a short scenario (the instructor's own exam signals in the transcripts describe scenario questions of this kind) and ask the student to explain the behavior with a named course concept. Comparison designs, where people or groups differ in one feature, are one good source (see the problem sets).
7. **Summary-slide coverage.** Check every "lessons learned"/anomaly bullet and every "explanation" term has an item, either as a correct answer or as an MC distractor.
8. **Definition and axiom-consequence MC items.** Every definition on the newest in-scope slides gets its own MC item where it is the tested answer (not only a distractor or a step inside a calculation). For each formal system in scope (preference axioms, probability axioms), write MC items about how two definitions on the slides relate, or what an axiom on the slides rules out. Also turn one-line implications stated in problem-set solutions or section notes into 1-point MC items rather than short-answer sub-parts. Each bullet of the closing summary slide that names an explanation or mechanism gets its own 1-point verbal MC, with distractors that misstate that definition. Slide examples of an anomaly become plain scenario MCs with no added alternatives: one continue-or-stop decision, as in the class poll. Use the polled example first, then items from the slide's example list in order of footprint. Only test properties that are stated or worked on in-scope slides or transcripts. Phrase stems using wording harvested from the quizzes and practice exam (Section 6, T6).
9. **Theory-feature MC items.** For each named theory, one item asking which element of that theory explains a described behavior, using other course concepts as distractors (basis: quiz items that classify what distinguishes a theory, and transcript signals asking how a theory explains a behavior).
10. **Rational-benchmark scenario MC.** For each anomaly where the rational prescription is clear, write a new everyday or business scenario and ask which choice or statement fits the rational benchmark, using harvested stem wording. Weight anomalies by footprint, not by a fixed item count.

Balance checks:
- Each in-scope lecture contributes points roughly in proportion to its footprint.
- The final in-scope topic (usually the newest material, e.g., the start of a new unit) gets a large quantitative problem if the practice exam has one, and may also appear in MC in proportion to its footprint.
- **No redundancy.** Each concept is tested in exactly one item across the whole exam. Exceptions: the highest-footprint concept can have both a short answer and a quantitative problem, and a concept whose slides recur across two lectures with their own example lists can get a second item in a different format or a clearly different setting. A quiz concept that already has a short answer does not also get an MC isomorph. Build the exam for breadth: one item per concept, as many concepts as the time budget allows, highest footprint first.
- **MC items are verbal** in a mixed-format exam, like the quiz and practice MC items: definitions, classifications and scenario judgments. Computation belongs to the quantitative section.
- **Quantitative isomorphs keep the practice problem's number of parts or fewer.** Replace parts with twisted versions; do not add parts.


### 6. Transformation operators (HOW items are written)

Apply exactly one main operator per item, plus optional twists.

- **T1 Definition recall.** Ask the student to explain what a core definition or assumption means (and why it matters). Key = the problem-set solution wording.
- **T2 Isomorph.** Keep the structure and the arithmetic steps; change the story, names, and numbers. Numbers stay clean (round, calculator-friendly, results to 4 decimals at most).
- **T3 Scenario explanation.** A short scenario, then ask the student to explain the behavior using course concepts. Answer: name the concept, then explain the mechanism.
- **T4 Direction sub-part.** Optional: a short sub-part asking for the direction of an effect, as the problem sets do; point value set by the blueprint.
- **T5 Twists** (use on isomorphs and quantitative parts, at least 2 twists across the exam):
  - Change the event being counted relative to the practice problem. If the practice key builds the identity that all exact counts sum to one, the hardest part should ask a threshold event that needs several exact-count probabilities subtracted from 1 (not just 1 − P(none)).
  - Use a definition or condition from the newest in-scope slides inside a computation.
  - Move the reference point, or ask the same event from two reference points. A basic value-function computation should match the level the instructor signals and the slide's simple examples: write the setup the way the problem sets do, with a stated reference level and a new level as dollar amounts, so the student computes the dollar change before applying the gain or loss branch; ask one gain part and one loss part.
  - Flip gain to loss (or the reverse) in a second part with the same reference point.
  - Change one parameter of a worked example.
- **T6 Classification MC.** Harvest the stem wording from the quizzes and the practice exam and reuse it (e.g., the "which of the following statements is correct" form, the "classify what distinguishes" form, the "[policy] attempts to address" form). Generic MC stems are also fine.
- **T7 Fallacy scenario MC.** Describe a person or firm in a situation that invites a known bias; three of the four options restate the biased reasoning in plausible words, with the correct letter varied; the correct option states the rational rule in course language.

#### MC option rules
- Exactly 4 options, a–d. One correct. Vary the correct letter across items.
- Distractor sources, in order of preference:
  1. The biased reasoning itself, in the scenario's words.
  2. A different course concept that sounds related (another bias or axiom).
  3. An overstatement using an absolute word (e.g., always, never, only).
  4. An option that misapplies a related course definition.
- For numeric MC items (MC-only exams), distractors are the numbers produced by named misconceptions: one ordering instead of all orderings, forgetting the complement, adding instead of multiplying, confusing P(A|B) with P(B|A), dropping a minus sign, comparing utility to dollars, using the wrong reference point.


### 7. Style rules

- Header block: course, instructor name, a no-sharing notice like the one on the quizzes, and an instructions paragraph (closed book and notes, non-graphing calculator, show work, total points).
- Section headers follow the practice exam's part names, with the section points added. State an expected answer length for short answers (the problem sets give one).
- Quantitative problems get a short descriptive title, as the problem-set problems do, followed by their points.
- People in scenarios have short first names; use two or three named people for comparison designs (as the problem sets do).
- Prefer real-life settings students know: investing, jobs, subscriptions, sports, school, shopping.
- Each part ends with its points in parentheses.


### 8. Answer key and rubric

For every item give: correct answer, the key text in problem-set-solution language, and point breakdown: split points between setup and answer for computations, and between naming the concept and explaining the mechanism for explanations. Verify every number by explicit arithmetic.


### 9. Criteria checks (gate before you finish)

Run each check and write PASS/FAIL with a one-line reason. Fix and re-run until all pass.

1. Scope: no item uses material past the boundary or on the Excluded list.
2. Signals: every T1 signal is honored (required items present, banned items absent).
3. Practice coverage: every practice exam item has an isomorph, and the largest practice problem maps to the largest exam problem.
4. Problem-set coverage: every in-scope problem set question type is used or deliberately skipped with a reason.
5. Summary coverage: every summary-slide bullet and explanation term appears as an answer or a distractor.
6. Blueprint: section points and total match Section 4; every item shows points.
7. Twists: at least 2 twists from T5 on quantitative or isomorph items.
8. MC quality: 4 options, one defensible answer, distractors follow the option rules, answer letters varied.
9. Transformation: no item is copied word for word from a source; each has a new story or new numbers (definition items and in-class setups used under Section 5 rule 5 excepted, though the question asked must be new).
10. Source trace: every item cites at least one T1–T3 source (file + question/slide).
11. Key verified: every number recomputed.
12. Size: the exam fits the announced time under the per-item-type time assumptions recorded in Parameters; item points follow the rubric split; quantitative problems justified by a practice item or an "I expect you to be able to do" signal.
13. Short answers: each is one open prompt; none names the concept the student must supply.
14. In-class setups: every flagged in-class example used, with the slide's own setup.
15. Redundancy: list each concept and the items that test it; only the allowed exceptions appear twice. MC items in a mixed exam contain no computation. Quantitative isomorphs have no more parts than their practice problem.

### 10. Output

Write one markdown file with: (1) Parameters, (2) Signals list, (3) Blueprint table, (4) the exam exactly as students would see it, (5) answer key with rubric, (6) source trace table (item → sources → operator → twists), (7) criteria check results.


### 11. Multiple-choice-only exams (format conversion)

When the announcement says the exam is multiple choice only, run Sections 1–6 as usual to get the mixed-format blueprint, then convert every item:

| Mixed-format item | Becomes |
|---|---|
| Short answer: define or explain a concept | 1 MC item: "Which statement correctly defines [concept]?" or a scenario followed by "Which concept best explains this?" Distractors: other course concepts that students confuse with it. |
| Short answer with a direction sub-part | 1 MC item whose options combine the mechanism and the direction (2 × 2 grid of right/wrong mechanism and right/wrong direction). |
| Two-person comparison scenario | 1 MC item: "Which concept best explains why [person A] and [person B] differ?" |
| Quantitative part | 1 MC item per part. The correct number plus 3 numbers produced by named misconceptions (Section 6, numeric MC rules). Keep the multi-part story: consecutive items share one setup. |
| Classification MC | unchanged |

Sizing: about one item per 2.5–3 exam minutes, each worth the same. Keep the footprint proportions from Section 3: a topic's share of items ≈ its share of points in the mixed blueprint.

Extra checks for MC-only exams:
- Every numeric item has at least two distractors that come from named misconceptions, with the misconception written next to each distractor in the key.
- Near-identical terms that students confuse (two biases, two definitions, two kinds of probability) each appear as a distractor where the other is the answer.
- No item needs more than about 4 minutes with a non-graphing calculator.


### 12. Add-on rules (general, from later testing)
- Keep the practice or worked example's first, simplest part as its own item; twist only the later parts.
- If the last in-scope slide of a unit states a definition in two forms (e.g., conditional and product), one computation must need the less obvious form.
- Count long transcript explanations (+1 each) and TA restatements (+1) toward a concept's footprint.
- When trimming for time, never cut a required definitional MC or a required item from a transcript "I will ask" signal.

---
