# Teaching layer and the remediation loop

Teaching is where the points come back. Build these alongside the bank.

## Theory page, cheat sheet and explanations


1. **Theory framework page:** one artifact that maps the course's umbrella models, and for each one its assumptions, axioms or properties, the conditions for each, and the behaviors that violate each, in the instructor's classification. Framework first, then how each sub-topic plugs into it.
2. **One-page cheat sheet:** every formula, rule and decision procedure on one printed page, each with when to use it and the classic trap. Verify it against the materials. Even if notes aren't allowed on the exam, it serves as her review sheet.
3. **Explanations on request,** in her style (`references/student-profile.md`). When a confusion repeats, add it to Learn as a new set instead of only answering in chat.
   - Example: in the first build she asked why the exponential model never reverses even though today is compared to tomorrow with δ. She also asked for δ versus the rate r and a completed tree in tree format.

---

## The remediation loop when she does poorly


When she misses a topic, run this loop. Do not just re-explain.

1. **Classify the miss.** Use her confidence, her reason or written answer, and the trap she picked. A miss is a slip, missing knowledge, a misconception, or a setup failure. Each type gets a different fix.
2. **Check the prerequisite concept underneath first.** If it is missing, teach that first.
3. **Contrast.** Show a correct solution and a tempting wrong one side by side, and ask her to explain the difference in one sentence.
4. **Fade.** Give a worked example, then one with a step removed, then two removed, then a full problem.
5. **Retest on a schedule:** a new isomorph the same day, after one day and after three days. **Mastery** means three correct answers in a row, marked Sure, on unseen items, at least one of them after a delay.
6. **Escalate on a repeat miss.** After a second miss, switch representation: graph to story to numbers. After a third, tell her the exact misconception to bring to office hours.
   - In the first build, "kink vs curve" was missed three or more times and "at least once" twice. Each time it got the same kind of explanation, which did not work.
7. **Mix it back in.** Once mastered, interleave the topic with its look-alikes.

Read her stored attempts from the db (`db_get` or `db_list` on `data/users/<uid>/...`) at the start of each session. Base every diagnosis on her real answers, never on a guess.

---
