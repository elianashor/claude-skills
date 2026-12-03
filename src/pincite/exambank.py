"""Check an exam-practice question bank and build the practice app from it.

    exambank check items.json [more.json ...] [--strict]
    exambank build --config config.json --items a.json [b.json ...] [--learn learn.json]
                   [--template app_template.html] --out app.html

`check` enforces the item contract in references/question-bank.md: schema, ids,
topics, rubric sums, MC answer cues (key length, letter balance), isomorph groups
and number formats. `build` merges config, items and Learn sets into the app
template and refuses to build a bank that fails `check`.

Standard library only, so a skill uploaded on its own still runs.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

__all__ = ["build", "check", "check_learn", "load_items", "main"]

TYPES = {"mc", "short", "quant"}
LETTERS = ("a", "b", "c", "d")
CONFIG_KEYS = (
    "course",
    "title",
    "eyebrow",
    "when",
    "scope",
    "examLabel",
    "gradeContext",
    "storageKey",
    "dbKey",
    "version",
    "updated",
    "sets",
    "topics",
)


def load_items(paths: list[str]) -> list[dict]:
    items: list[dict] = []
    for p in paths:
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        items.extend(data["items"] if isinstance(data, dict) else data)
    return items


def _num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def check(items: list[dict], topics: list[str] | None = None, strict: bool = False) -> list[str]:
    """Return a list of problems ('ERROR ...' or 'WARN ...'). Empty means the bank passes."""
    out: list[str] = []
    ids = Counter(q.get("id") for q in items)
    for i, n in ids.items():
        if n > 1:
            out.append(f"ERROR {i}: duplicate id")
    letters = Counter()
    for q in items:
        qid = q.get("id", "?")
        ty = q.get("type", "mc")

        def err(m: str, _q: str = qid) -> None:
            out.append(f"ERROR {_q}: {m}")

        def warn(m: str, _q: str = qid) -> None:
            out.append(f"WARN {_q}: {m}")

        if ty not in TYPES:
            err(f"type {ty!r} not one of {sorted(TYPES)}")
            continue
        for k in ("id", "set", "topic", "source"):
            if not q.get(k):
                err(f"missing {k}")
        if topics is not None and q.get("topic") not in topics:
            err(f"topic {q.get('topic')!r} is not in the config topics")
        if ty == "mc":
            opts = q.get("options") or {}
            if sorted(opts) != list(LETTERS):
                err("options must be exactly a-d")
                continue
            ans = q.get("answer")
            if ans not in LETTERS:
                err("answer must be a letter a-d")
                continue
            letters[ans] += 1
            wrong = [x for x in LETTERS if x != ans]
            for x in wrong:
                if not (q.get("why") or {}).get(x):
                    err(f"no 'why' for wrong option {x}")
                if not (q.get("trap") or {}).get(x):
                    warn(f"no 'trap' label for wrong option {x}")
            if not q.get("explanation"):
                err("missing explanation")
            key_len = len(opts[ans])
            longest_other = max(len(opts[x]) for x in wrong)
            if key_len > longest_other * 1.2 and key_len - longest_other > 8:
                err(f"length cue: key ({key_len} chars) is >20% longer than every distractor ({longest_other})")
            if any("all of the above" in opts[x].lower() or "none of the above" in opts[x].lower() for x in LETTERS):
                warn("uses all/none of the above")
            pts = q.get("points", 1)
            if pts != 1:
                warn(f"MC worth {pts} points (expected 1)")
        elif ty == "short":
            rub = q.get("rubric") or []
            if not rub:
                err("short answer needs a rubric")
            if any(not _num(r.get("pts")) or not r.get("text") for r in rub):
                err("every rubric line needs pts and text")
            total = sum(r.get("pts", 0) for r in rub if _num(r.get("pts")))
            if "points" in q and q["points"] != total:
                err(f"points {q['points']} != rubric total {total}")
            if not q.get("model"):
                err("missing model answer")
            if not q.get("stem"):
                err("missing stem")
        else:
            parts = q.get("parts") or []
            if not parts:
                err("quant item needs parts")
            labels = [p.get("label") for p in parts]
            if len(set(labels)) != len(labels) or not all(labels):
                err("part labels must be present and unique")
            total = 0
            for p in parts:
                lab = p.get("label", "?")
                kind = p.get("kind") or ("number" if _num(p.get("answer")) else "text")
                rub = p.get("rubric") or []
                if not rub:
                    err(f"part {lab}: no rubric")
                ppts = sum(r.get("pts", 0) for r in rub if _num(r.get("pts")))
                if "points" in p and p["points"] != ppts:
                    err(f"part {lab}: points {p['points']} != rubric total {ppts}")
                total += ppts
                if kind == "number" and not _num(p.get("answer")):
                    err(f"part {lab}: numeric part needs a numeric answer")
                if kind == "number" and "tol" in p and (not _num(p["tol"]) or p["tol"] < 0):
                    err(f"part {lab}: bad tol")
                if not p.get("solution"):
                    err(f"part {lab}: missing worked solution")
                if not p.get("stem"):
                    err(f"part {lab}: missing stem")
            if "points" in q and q["points"] != total:
                err(f"points {q['points']} != sum of parts {total}")
            if not q.get("setup"):
                err("quant item needs a setup with every number")
    isos = Counter(q.get("iso") for q in items if q.get("iso"))
    for g, n in isos.items():
        if n < 2:
            out.append(f"WARN iso group {g!r} has one item, so a miss there has no unseen retest")
    if sum(letters.values()) >= 8:
        expect = sum(letters.values()) / 4
        for x in LETTERS:
            if letters[x] < expect * 0.5 or letters[x] > expect * 1.6:
                out.append(f"WARN answer letters unbalanced: {dict(sorted(letters.items()))}")
                break
    if strict:
        out = [m.replace("WARN", "ERROR", 1) for m in out]
    return out


def check_learn(learn: list[dict]) -> list[str]:
    """Validate Learn sets (match grids and write-on-the-tree drills). Empty means they pass."""
    out: list[str] = []
    ids = Counter(s.get("id") for s in learn)
    for i, n in ids.items():
        if n > 1:
            out.append(f"ERROR learn {i}: duplicate id")
    for s in learn:
        sid = s.get("id", "?")

        def err(m: str, _s: str = sid) -> None:
            out.append(f"ERROR learn {_s}: {m}")

        for k in ("id", "title", "intro", "steps"):
            if not s.get(k):
                err(f"missing {k}")
        if s.get("type") == "treewrite":
            for pi, pr in enumerate(s.get("problems") or []):
                st = pr.get("states") or []
                if len(st) != 2 or pr.get("asked") not in (0, 1):
                    err(f"problem {pi}: needs two states and asked = 0 or 1")
                    continue
                if any(not x.get("kw") or not _num(x.get("p")) or not _num(x.get("lik")) for x in st):
                    err(f"problem {pi}: every state needs kw, p and lik")
                    continue
                if abs(st[0]["p"] + st[1]["p"] - 1) > 1e-9:
                    err(f"problem {pi}: first-branch probabilities must sum to 1")
                joint = [x["p"] * x["lik"] for x in st]
                post = joint[pr["asked"]] / sum(joint)
                if not _num(pr.get("ans")) or abs(post - pr["ans"]) > 0.0005:
                    err(f"problem {pi}: ans {pr.get('ans')} but Bayes gives {post:.4f}")
                if not (pr.get("ev") or {}).get("kw"):
                    err(f"problem {pi}: ev needs kw")
            if not s.get("problems"):
                err("treewrite set needs problems")
            continue
        cols, rows = s.get("cols") or [], s.get("rows") or []
        if not cols or not rows:
            err("match set needs cols and rows")
            continue
        for ri, r in enumerate(rows):
            if not isinstance(r, list) or len(r) < 2 or not isinstance(r[1], list) or len(r[1]) != len(cols):
                err(f"row {ri}: must be [label, [one answer per column], optional extras]")
        if s.get("perRow"):
            if len(s.get("kinds") or []) != len(cols):
                err("perRow sets need kinds, one per column")
        for k in s.get("extra") or {}:
            if not str(k).isdigit() or int(k) >= len(cols):
                err(f"extra key {k!r} must be a column index")
    return out


def _fill_points(items: list[dict]) -> None:
    for q in items:
        q.setdefault("type", "mc")
        if q["type"] == "mc":
            q.setdefault("points", 1)
        elif q["type"] == "short":
            q["points"] = sum(r["pts"] for r in q["rubric"])
        else:
            for p in q["parts"]:
                p["points"] = sum(r["pts"] for r in p["rubric"])
            q["points"] = sum(p["points"] for p in q["parts"])


def build(config: dict, items: list[dict], learn: list[dict], template: str) -> str:
    missing = [k for k in CONFIG_KEYS if k not in config]
    if missing:
        raise ValueError(f"config is missing {missing}")
    topics = config["topics"]
    problems = [m for m in check(items, [t["id"] for t in topics]) + check_learn(learn) if m.startswith("ERROR")]
    if problems:
        raise ValueError("bank fails check:\n" + "\n".join(problems))
    _fill_points(items)
    cfg = {k: v for k, v in config.items() if k != "topics"}

    def esc(o) -> str:
        return json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")

    for ph in ("__CONFIG__", "__DATA__", "__LEARN__"):
        if template.count(ph) != 1:
            raise ValueError(f"template must contain {ph} exactly once")
    return (
        template.replace("__CONFIG__", esc(cfg))
        .replace("__DATA__", esc({"topics": topics, "items": items}))
        .replace("__LEARN__", esc(learn))
    )


def _default_template() -> Path | None:
    here = Path(__file__).resolve().parent
    repo_copy = here.parent.parent / "plugins" / "exam-prep" / "skills" / "exam-prep" / "assets" / "app_template.html"
    for cand in (here.parent / "assets" / "app_template.html", here / "app_template.html", repo_copy):
        if cand.exists():
            return cand
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="exambank", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="validate a question bank")
    c.add_argument("items", nargs="+")
    c.add_argument("--config", help="config.json, to check topic ids")
    c.add_argument("--learn", help="learn.json, to check Learn sets")
    c.add_argument("--strict", action="store_true", help="treat warnings as errors")
    b = sub.add_parser("build", help="build the practice app")
    b.add_argument("--config", required=True)
    b.add_argument("--items", nargs="+", required=True)
    b.add_argument("--learn")
    b.add_argument("--template")
    b.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "check":
        items = load_items(a.items)
        topics = None
        if a.config:
            topics = [t["id"] for t in json.loads(Path(a.config).read_text(encoding="utf-8"))["topics"]]
        msgs = check(items, topics, a.strict)
        if a.learn:
            msgs += check_learn(json.loads(Path(a.learn).read_text(encoding="utf-8")))
        for m in msgs:
            print(m)
        errors = sum(m.startswith("ERROR") for m in msgs)
        kinds = Counter(q.get("type", "mc") for q in items)
        print(f"-- {len(items)} item(s) {dict(kinds)}: {errors} error(s), {len(msgs) - errors} warning(s)")
        return 1 if errors else 0
    tpl = Path(a.template) if a.template else _default_template()
    if not tpl:
        print("no template found; pass --template", file=sys.stderr)
        return 2
    config = json.loads(Path(a.config).read_text(encoding="utf-8"))
    learn = json.loads(Path(a.learn).read_text(encoding="utf-8")) if a.learn else []
    try:
        html = build(config, load_items(a.items), learn, tpl.read_text(encoding="utf-8"))
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 1
    Path(a.out).write_text(html, encoding="utf-8")
    print(f"wrote {a.out} ({len(html):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
