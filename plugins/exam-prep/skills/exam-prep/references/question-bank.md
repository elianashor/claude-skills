# Question bank: sets, item rules and schema

Build the bank in this schema, then run `scripts/exambank.py check` until it reports zero errors.

Build these sets in the schema below.

| Set | What it is |
|---|---|
| `predicted` | The predicted final, in exam order, with points. |
| `extra` | Targeted practice. About twice as many items on her error-profile weak spots as on other topics, covering every topic at least once. |
| `theory` | Definitions, axioms, conditions, violations and "which property does this behavior break" items. One per formal property the course states. |
| `retest` | For every item she misses on the first try, two new **isomorphs**: same concept and task, new story and numbers, ideally a different trap. Write them with the bank, tag them with the same `iso` id, and add more as she works. |
| MC bank | Classification and scenario MC for every in-scope lecture. Make sure the early-course lectures have MC too. |

### Item rules (MUST)
- **Distractors come from real errors.** Draw first on her logged traps, then the misconceptions the instructor names, then the algorithm's option rules. Every wrong option carries `why` (why it is wrong) and `trap` (the name of the misconception).
- **No cues.** The correct option is never the longest; if it is, rewrite the distractors to match its length. Vary letters evenly. In the first build, many keys were the longest option and had to be fixed after release.
- **Short answers** are one open prompt that does not name the concept she must supply. Each has a model answer in the instructor's key language and a rubric written like the course's grading rubric (Exam 1 style: 1 point for naming the concept, 1 point for the mechanism, plus 1 point per further required idea).
- **Quantitative problems** are multi-part, with setup and answer points split per part. They include worked solutions with every number shown. Keep the first, simplest part plain and put the twists in later parts.
- **Isomorph groups.** Tag items that test the same skill with the same `iso` id, so retests always draw an unseen item.
- **Scope.** No item uses anything outside the exam scope or on the algorithm's Excluded list.

---


The app reads `{ "topics": [...], "items": [...] }`.

**Topics.** These are built from this class's lecture structure: `{ "id": "snake_case", "name": "Readable name", "lectures": "Lec 3-4" }`. Use 8 to 15 topics that follow the course's own units, and give each item exactly one.

**Every item has:**
- `id`: prefix by set. F = predicted final, E = targeted practice, T = theory, R = retest, B = MC bank.
- `set`, `topic`, `type` ("mc" | "short" | "quant").
- `source`: a short trace to a file plus a question or slide number.
- `points`.
- `iso`: optional. Items sharing it test the same skill and serve as retests of each other.

**type "mc"** (1 point)
```json
{ "type":"mc", "setup":"optional scenario", "stem":"...",
  "options":{"a":"..","b":"..","c":"..","d":".."}, "answer":"c",
  "why":{"a":"why a is wrong","b":"...","d":"..."},
  "trap":{"a":"3-6 word misconception name","b":"...","d":"..."},
  "explanation":"why the answer is right, in key language" }
```

**type "short"** (written explanation; points = rubric total)
```json
{ "type":"short", "setup":"optional", "stem":"one open prompt that does not name the concept",
  "length":"2-3 sentences",
  "model":"full-credit answer in the instructor's key language",
  "rubric":[{"pts":1,"text":"Names X (or Y)"},{"pts":1,"text":"Explains the mechanism: ..."}],
  "common_errors":["tempting wrong idea and why it is wrong"] }
```

**type "quant"** (multi-part computation; points = sum of parts)
```json
{ "type":"quant", "title":"Short title", "setup":"story with every number",
  "parts":[{ "label":"a", "stem":"...", "points":2,
             "kind":"number", "answer":0.1296, "tol":0.001, "unit":"",
             "rubric":[{"pts":1,"text":"Setup: ..."},{"pts":1,"text":"Answer: 0.1296"}],
             "solution":"worked steps with every number shown" }] }
```
- `kind` "text" parts carry a short text `answer` and are graded by rubric.
- Probabilities are decimals. Money parts use `"unit":"$"`.
- Default tolerance is max(0.005, 1% of the answer).

**Attempt record** (stored per item, per user):
```json
{ "first":"correct|incorrect", "firstPts":1, "pts":1, "max":1, "r":"correct|incorrect",
  "n":1, "t":1796315348000, "firstConf":"guess|unsure|sure|null",
  "firstChoice":"b", "choice":"c",
  "text":"her short answer", "vals":{"a":"0.13"},
  "hits":[true,false] or {"a":[true,true]},
  "graded":true, "by":"claude|self|auto", "fb":"Claude feedback" }
```
- `first` means full credit on the first scored try.
- When she grades her first attempt more than once, `firstPts` updates. A later attempt never changes it.

---
## Learn set schema (`learn.json`, an array)

**Match grid.** Options in each column are pooled from every row's answer in that column plus `extra` distractors, then shuffled with a fixed seed.
```json
{ "id":"elasticity", "title":"Elasticity types", "intro":"Match each case...",
  "cols":["Elasticity","Main reason"],
  "rows":[["Gasoline next week",["Inelastic","Few short-run substitutes"]]],
  "extra":{"0":["Unit elastic"],"1":["It is a luxury"]},
  "steps":["Draw-it-out step 1", "step 2"],
  "svg":"optional <svg> with <g data-s="1">...</g> groups revealed one step at a time" }
```
For options per problem, set `"perRow":true`, add `"kinds"` (one per column; columns of the same kind share a pool), and give each row a third element of extra distractors keyed by kind.

**Write on the tree** (`"type":"treewrite"`). She types the first-branch labels, their probabilities, the evidence labels, the likelihoods, the joint probabilities and the answer. Each box is graded on its own. `asked` is the index of the state the question asks about; `ans` must equal the Bayes posterior of that state (`exambank check --learn` verifies it).
```json
{ "id":"tree", "type":"treewrite", "title":"Set up the tree", "intro":"...", "steps":["The first branches are what you don't observe.", "..."],
  "problems":[{ "q":"2% of laptops are defective. A test flags 90% of defective ones and 5% of good ones. A laptop is flagged. How likely is it defective?",
    "asked":0,
    "states":[{"name":"Defective","kw":["defect","bad"],"not":["not defect"],"p":0.02,"lik":0.9},
              {"name":"Good","kw":["good","fine","not defect"],"not":["flag"],"p":0.98,"lik":0.05}],
    "ev":{"name":"Flagged","kw":["flag"]}, "ans":0.2687 }] }
```
`kw` are the words that identify a state, `not` are phrases that disqualify it (negations such as "not flagged" must never match "flagged").

## Per-item mini-lesson (optional `lesson` field, shown in Learn under From your misses)
```json
"lesson": { "frame":"Which framework this sits in, one line",
            "why_tempting":"Why the trap answer looks right and why it is wrong",
            "right":"The correct solution, laid out to contrast with the trap",
            "faded":["Step 1 with the work shown","Step 2: you do this step","Step 3: you do this step"] }
```
Without it the app falls back to the item's why/explanation, model answer or worked solution. Write a `lesson` for every item in the predicted and targeted sets.
