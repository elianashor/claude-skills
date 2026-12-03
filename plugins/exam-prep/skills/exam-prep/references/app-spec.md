# Practice app specification

The app is one Claude artifact. Read the artifact tool's `guide` (pages, then design) and `describe_capabilities` before building, and declare `db`, `user` and `sample`.

Build one Claude artifact page. Before writing it, read the artifact tool's `guide` (pages topic, then design) and `describe_capabilities`. Declare the `db`, `user` and `sample` capabilities. Details are below. The required features:

1. **Practice tab.**
   - Question map of chips colored by first-try result: full credit, missed then fixed, missed or partial.
   - Filters: set, topic, type (MC, short, quant) and show (all, not answered, missed on first try, shaky).
   - Questions can be clicked through in order or opened individually. Left and right arrow keys move between them.
2. **Three answer types.**
   - **MC:** radio options and Check.
     - A wrong pick shows the trap label and why that option is wrong.
     - "Try again" lets her pick again. "Show the answer" reveals the key.
     - "Try a similar question" links to an unanswered item on the same topic.
   - **Short answer:** a text box. Submit is blocked if the box is empty; trying first is the point.
     - After Submit, Claude grades strictly against the rubric (prompt in `references/claude-prompts.md`) and returns JSON hits plus 2–3 lines of feedback.
     - She sees each rubric line as a checkbox pre-ticked by Claude, and can change any tick and update the score.
     - Self-grading works when Claude is unavailable.
     - The full-credit model answer and common mistakes are shown below.
   - **Quantitative:** one input per part. Number parts accept decimals, percents and fractions and are checked automatically within a tolerance. Text parts are graded like short answers.
     - Each part's rubric lets her claim setup credit when her number was wrong.
     - Solutions stay hidden until she checks again or taps "Show solutions."
3. **Confidence rating, which she can turn on or off.**
   - A switch labeled "Ask how sure I am" sits in the filter bar. It is on by default, is saved, and syncs across her devices.
   - When on, she taps Guessing, Unsure or Sure before her first check of each item. Check is blocked until she picks, and the hint names the switch as the way out.
   - When off, nothing is asked.
   - First-try confidence is stored with the attempt.
   - A miss marked Sure, or a right answer marked Guessing, is **shaky**. Shaky items get a note on the result, a "Shaky" filter and a Progress card. Confident errors are the most likely to come back after a delay.
4. **Cross-out on MC options.**
   - Right-click on a Mac or computer. Press and hold for about 450 ms on a phone (touch or pen pointers).
   - Either one toggles a strike-through and dims the option.
   - Moving more than 10 px cancels the hold.
   - The click that follows a hold must not select the option.
   - Android fires contextmenu after a long press, so ignore any contextmenu within 900 ms of a hold.
   - Crossing out a selected option unselects it, and selecting a crossed option un-crosses it.
   - Cross-outs persist per question.
   - Turn off text selection and the iOS callout on options.
   - A one-line hint under the options explains both gestures.
5. **Scoring.**
   - Everything is in points. MC is worth 1 point. Short and quant items are worth their rubric totals.
   - Track first-try points separately from latest points. **First try is what the exam measures.**
6. **Learn tab. She likes this feature most, so build it fully.** It has two parts.
   - **"From your misses" (MUST).** Every item she misses or gets partial credit on, on the first try, appears here automatically with a mini-lesson built for that exact miss:
     1. The framework it sits in, in one line.
     2. Why her answer was tempting and why it is wrong, using her actual pick, text or numbers.
     3. A correct solution side by side with the tempting wrong one.
     4. A faded worked example.
     5. Two unseen isomorph retests, scored like Practice.
     - Pre-write one mini-lesson per item and per trap, so the lesson appears instantly with no wait.
     - Sort the list by points lost, then by how often the same trap repeats.
     - An entry clears only when the mastery rule in `references/teaching.md` is met. Until then it shows its next retest date (same day, +1 day, +3 days).
   - **Concept sets.** Interactive teaching sets for her weak spots, built from this list:
   - **Matching quizzes** with options per problem. Shared option lists across problems were "not effective" in her words.
   - **Draw-it-out walkthroughs:** an SVG that reveals one step at a time and asks her to do each step on paper first.
   - **Write-on-the-diagram drills,** for example writing the labels and probabilities directly onto a probability tree with grading per branch and per number. After trying matching, she asked: "just let me write onto the tree directly."
   - **Contrast pairs, spot-the-error, complete-the-chain, predict-then-compute,** and **sketch-and-mark** a graph (see `references/question-bank.md` for the Learn schema).
   - Every set ends in recall, not rereading.
   - Use new problems she has not seen. Do not reuse the textbook's headline example.
7. **Progress and Diagnostic tabs.** Both update live as she answers.
   - Stats: questions answered, the share of points earned on first try and now, and the predicted-final first-try score.
   - A bar per topic with a status: Strong is at least 80% first-try points with at least 3 answered. Needs help is under 60%. Anything in between is Building.
   - "Still wrong, retry these."
   - The Shaky card.
   - **Traps that caught you:** MC first-pick traps grouped and counted, since the same trap twice is a pattern.
   - **Points you lost on written answers:** every unearned rubric line.
   - **Do next:** her most frequent trap and the weakest topics, each with a link to an unanswered item.
   - An optional **Claude-written diagnostic** with fixed headings: What you have, What keeps catching you, Review tonight. It is built only from her stored attempts and the stored keys, then saved and synced.
8. **Persistence and sync (MUST).**
   - localStorage first, then the account copy at `db.doc("data/users/"+uid+"/<examKey>")`.
   - Merge per item by timestamp, newest wins, and push local changes the account copy is missing.
   - Live `onSnapshot` sync with "Synced from another device."
   - A save-state label ("Saved to your account", "Saved in this browser only").
   - Flush on `visibilitychange`.
   - Store settings and cross-outs with timestamps too.
9. **Explain button** on every question. It runs only if `sample` is available. It gives a bullet-note walkthrough grounded in the stored key, using her actual answers, with the headings: The big idea, Why the answer is right, The trap, How to spot it on the exam.

10. **Install on her phone and laptop, with automatic updates (MUST).**
   - Publish the app as one artifact and keep its slug. Every later change is a republish of that same artifact (`publish_version` or `edit_version` with the current `base_version`), never a new artifact.
   - The same link and the installed copies then always load the newest version. Open pages move to the new version at their next quiet moment. Use the `deadline` option only for an urgent fix, such as a wrong answer key.
   - Laptop: the artifact can be installed from Claude as a Mac or Windows app. Check the current install steps in the artifact `guide` and give her the exact steps.
   - Phone: check what the platform supports today (the Claude app, or opening the link in Safari and using Share, then Add to Home Screen). Test it, then give her the steps that work. Do not claim an install path you have not confirmed.
   - Show the version and the last-updated date in the app footer, so she can see an update arrived.
11. **Progress survives every update (MUST).**
   - Never change the localStorage key, the db path (`data/users/<uid>/<examKey>`) or any item id after release. Progress is keyed by item id.
   - To fix an item, edit it under the same id. To retire an item, hide it with `retired:true` instead of deleting it.
   - If the stored data shape must change, add a `schemaVersion` and a migration that runs on load and keeps every old attempt.
   - Before every republish, load the new build with a copy of her current saved data (read it with `db_get`). Confirm her answered count, scores, confidence settings, cross-outs and Learn progress are unchanged.
   - Save on every answer, on every setting change, and when the page is hidden. Show the save state ("Saved to your account", "Synced from another device").
12. **Comment on any question (MUST).** Every question and every Learn set has a "Comment" button. It opens a short form with three choices and a text box:
    - "Something's wrong with this question" (a wrong key, unclear wording, out of scope).
    - "Explain the concepts behind this."
    - "Other."
   - The comment is saved to `data/users/<uid>/comments/<commentId>` with the item id, the choice, her text, her current answer and score on that item, and a timestamp. It is shown under the question with a status: Sent, Answered, or Fixed.
   - Your reply is written back to the same record and shown under the question in the app, in her style (`references/student-profile.md`).
   - Also enable the artifact platform's own comments if they are available, and use the artifact `watch` tool if it is offered, so her comments reach you.
13. **How you handle her comments (MUST, at the start of every session and whenever one arrives).**
   - Read them with `db_list` on her comments path, plus `read_comments` or `read_all_comments` for platform comments.
   - **"Something's wrong":**
     1. Re-check the item against the course materials and have the blind solver re-check it.
     2. If she is right, fix it under the same id, republish, and set the comment to Fixed with a one-line note of what changed. Re-score her attempt if the key changed.
     3. If the item was right, reply with the reason and the source.
   - **"Explain the concepts":**
     1. Answer in chat in her style: framework first, then the what, why, how and when, then a worked example.
     2. Write the same explanation into the comment record, so it appears under the question in the app.
     3. If the same concept has confused her before, add a Learn set for it.
   - Never leave a comment unanswered at the end of a session.

### App testing (MUST, before you publish)
- Syntax-check the extracted script with `node --check`.
- Run Playwright at desktop width (900 px) and phone width (390 px, has_touch).
  - Answer one item of each type, including the empty-submit and missing-confidence cases.
  - Self-grade a short answer and claim quant setup credit.
  - Right-click to cross out; select a crossed option.
  - Dispatch a real touch long-press through CDP `Input.dispatchTouchEvent` and confirm it crosses out without selecting.
  - Toggle confidence off and confirm no rating is asked.
  - Open Progress and Diagnostic.
  - Zero console errors.
- Screenshot both widths and look at them. Fix overlaps in SVG labels.
- Reload and confirm the progress persisted.
- Republish a test change to the same artifact. Confirm the open page and a second device move to the new version with all progress intact.
- Post a test comment of each type. Confirm it is saved and shows its status, and that a reply written to the record appears under the question.
- Miss an item on purpose and confirm it appears in Learn under "From your misses" with its mini-lesson and retests.

---

## Starting point: the tested template
`assets/app_template.html` already implements the Practice, Learn (with From your misses), Progress and Diagnostic tabs. It covers all three answer types, Claude and self grading, the confidence switch, cross-out, comments with replies, the version footer, and localStorage plus db sync with merge. Do not rewrite it from scratch.
- Fill `config.json`. Its fields: course, title, eyebrow, when, scope, examLabel, gradeContext, storageKey, dbKey, version, updated, sets as [id, label] pairs in filter order, and topics.
- Build with `scripts/exambank.py build`.
- Change the template only to add something this spec requires that it lacks, and re-run `scripts/examtest.py` after every change.

## Data paths the template uses
| Doc | Holds |
|---|---|
| `data/users/<uid>/<dbKey>` | attempts, current item, Learn state, settings, cross-outs |
| `data/users/<uid>/<dbKey>_diag` | the written diagnostic |
| `data/users/<uid>/<dbKey>_comments` | `{ c: { <commentId>: { item, kind: wrong, explain or other, text, ans, t, status: sent, answered or fixed, reply } }, t }` |

To reply to a comment, read the comments doc (`db_get`), then set that comment's `reply`, its `status` and `t` to the current time in milliseconds. Write it back with `db_str_replace` or `db_write`. Every open copy shows the reply at once, because the newest `t` wins the merge. Check with `db_rules_get` that you can write the doc; if not, fix the artifact's declared rules first.


## Implementation details


**Layout.** One self-contained HTML page with a calm, exam-like "blue book" look:
- A cover band with the class, exam date and time, scope, and an "answered" count.
- Sticky tabs: Practice, Learn, Progress, Diagnostic.
- One working column that stacks on a phone.
- Light and dark themes.
- 44 px touch targets and 16 px inputs, so iOS doesn't zoom.

**Data embedding.** The item JSON and the Learn JSON are embedded as `<script type="application/json">` blocks. Escape `<` as `<`. A small build script merges the item files and Learn sets into the page.

**Boot order.**
1. Read localStorage.
2. Render.
3. `window.claude.use("db")`, `use("user")` and `use("sample")`, in parallel with a 10-second timeout.
4. `user.id()`.
5. `get` the progress doc and diagnostic doc, then merge newest-wins per item, per Learn set, per cross-out and for settings.
6. Write back if local is newer.
7. Subscribe with `onSnapshot`. Skip snapshots that have `metadata.hasPendingWrites`.

Writes are debounced (400 ms, or 1,200 ms for quiet saves) and chained so they never overlap. Without db or user, the app runs on localStorage and says so.

**Confidence switch.** `S.settings = { conf: true, t }`, shown in the filter bar.
- The Guessing / Unsure / Sure buttons appear only when the switch is on and the item has no attempt yet.
- They are held in memory until Check, then saved as `firstConf`.

**Cross-out.** `S.x[itemId] = { l: ["a","c"], t }`. Listeners:
- `contextmenu`: preventDefault and toggle, ignored within 900 ms of a long-press.
- `pointerdown`, but not for mouse: a 450 ms timer, cancelled by moving more than 10 px or by pointerup, pointercancel or pointerleave.
- When the timer fires: toggle, set a suppress flag for 900 ms, and vibrate 12 ms if supported.
- `click` (capture phase): if suppressed, preventDefault and stopPropagation.
- `change` on the radio: if it is crossed, un-cross it.

CSS: `.opt{user-select:none;-webkit-touch-callout:none;touch-action:manipulation}`, and `.opt.is-x{opacity:.5}` with line-through on the letter and text.

**Grading flow for short and quant.**
1. Submit creates or updates the attempt with `graded:false`.
2. Number parts are auto-scored. If no part needs a text grade, the score commits right away with `by:"auto"`.
3. Otherwise, if `sample` exists, Claude grades (`references/claude-prompts.md`). The JSON is parsed between the first `{` and the last `}`. Hits are committed with `by:"claude"` and the feedback is stored.
4. If grading fails, a status line asks her to tick the rubric and save.
5. Any tick she changes becomes a draft. "Update score" commits it with `by:"self"`.
6. "Write a new answer" or "Try again" reopens the inputs, increments `n` and keeps `firstPts`.

**Number parsing.**
- Strip spaces, commas and `$`, and map the unicode minus to `-`.
- A trailing `%` divides by 100. `a/b` divides.
- If the answer is a probability of at most 1 and she typed a value from 1 to 100 without `%`, also accept value/100.

**Learn set formats.** Learn state is stored per set: `{ a:{}, checked, step, t }`.

| Format | Data | Behavior |
|---|---|---|
| Match (per problem) | `rows:[[label,[answers per column],{extra distractors per column}]]`, `cols`, `perRow:true` | Seeded shuffle per row. Check marks each cell; red cells show the right answer. |
| Draw it out | `svg` with `<g data-s="n">` groups, `steps:[...]` | Reveal one step at a time with Back and Next; she draws each step on paper first. |
| Write on the diagram | `problems:[{story, tree structure, answers, tolerances}]` | Text inputs on each branch label and probability. Each is graded separately, with fix notes. The label grader handles negation (for example "not flagged" must not match "flagged"). |
| Contrast pair | two setups that differ in one feature | She names what changed and why the answer changes. |
| Spot the error | a worked solution with one planted error | She finds and fixes it. |
| Complete the chain | a causal chain with blanks (for example: shape of utility, then CE vs EV, then premium, then attitude) | Fill forward, then backward. |
| Predict, then compute | a problem | She commits to a direction or rough size before the solution is shown. |
| Sketch and mark | a graph with click-to-place points | She marks, for example, a kink versus curvature. |

**Progress math.**
- The share of points earned on first try is Σ firstPts / Σ max over scored items.
- Topic status: Strong is at least 80% with at least min(3, topic size) scored. Needs help is under 60%. Anything in between is Building.

**Diagnostic "Do next."**
1. The most frequent MC trap, with a link to its first item.
2. The two weakest topics, each with a link to an unanswered item.
3. A list of topics not started.

---
