"""exambank: the question-bank contract and the practice-app build."""

import copy
import json
import re
import shutil
import subprocess

import pytest

from conftest import ROOT
from pincite import exambank

EX = ROOT / "examples/exam-prep"
TEMPLATE = ROOT / "plugins/exam-prep/skills/exam-prep/assets/app_template.html"


@pytest.fixture
def bank():
    cfg = json.loads((EX / "config.json").read_text(encoding="utf-8"))
    items = json.loads((EX / "items.json").read_text(encoding="utf-8"))
    learn = json.loads((EX / "learn.json").read_text(encoding="utf-8"))
    return cfg, items, learn


def errors(msgs):
    return [m for m in msgs if m.startswith("ERROR")]


def test_example_bank_passes_strict(bank):
    cfg, items, learn = bank
    topics = [t["id"] for t in cfg["topics"]]
    assert exambank.check(items, topics, strict=True) == []
    assert exambank.check_learn(learn) == []


def test_length_cue_is_caught(bank):
    _, items, _ = bank
    q = copy.deepcopy(next(i for i in items if i["type"] == "mc"))
    q["options"][q["answer"]] += " because that is what the definition on the summary slide says"
    assert any("length cue" in m for m in errors(exambank.check([q])))


def test_rubric_sum_and_missing_why_are_caught(bank):
    _, items, _ = bank
    s = copy.deepcopy(next(i for i in items if i["type"] == "short"))
    s["points"] = 5
    m = copy.deepcopy(next(i for i in items if i["type"] == "mc"))
    wrong = next(k for k in "abcd" if k != m["answer"])
    del m["why"][wrong]
    msgs = errors(exambank.check([s, m]))
    assert any("rubric total" in x for x in msgs)
    assert any("no 'why'" in x for x in msgs)


def test_quant_numeric_answer_required(bank):
    _, items, _ = bank
    q = copy.deepcopy(next(i for i in items if i["type"] == "quant"))
    q["parts"][0]["answer"] = "0.343"
    assert any("numeric answer" in x for x in errors(exambank.check([q])))


def test_tree_drill_answer_must_match_bayes(bank):
    _, _, learn = bank
    tree = copy.deepcopy(next(s for s in learn if s.get("type") == "treewrite"))
    tree["problems"][0]["ans"] = 0.9
    assert any("Bayes gives" in x for x in exambank.check_learn([tree]))


def test_single_item_iso_group_warns(bank):
    _, items, _ = bank
    q = copy.deepcopy(items[0])
    q["iso"] = "lonely"
    assert any("one item" in m for m in exambank.check([q]))


def test_build_embeds_and_refuses_bad_banks(bank):
    cfg, items, learn = bank
    html = exambank.build(cfg, copy.deepcopy(items), learn, TEMPLATE.read_text(encoding="utf-8"))
    assert "__DATA__" not in html and "__CONFIG__" not in html and "__LEARN__" not in html
    data = json.loads(html.split('id="qdata">', 1)[1].split("</script>", 1)[0])
    quant = next(i for i in data["items"] if i["type"] == "quant")
    assert quant["points"] == sum(p["points"] for p in quant["parts"])
    bad = copy.deepcopy(items)
    bad[0]["topic"] = "not-a-topic"
    with pytest.raises(ValueError, match="bank fails check"):
        exambank.build(cfg, bad, learn, TEMPLATE.read_text(encoding="utf-8"))


def test_cli_build_uses_the_skill_template(tmp_path):
    out = tmp_path / "app.html"
    rc = exambank.main(
        [
            "build",
            "--config",
            str(EX / "config.json"),
            "--items",
            str(EX / "items.json"),
            "--learn",
            str(EX / "learn.json"),
            "--out",
            str(out),
        ]
    )
    assert rc == 0 and out.stat().st_size > 50_000


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_built_app_script_parses(tmp_path, bank):
    cfg, items, learn = bank
    html = exambank.build(cfg, copy.deepcopy(items), learn, TEMPLATE.read_text(encoding="utf-8"))
    js = re.findall(r"<script>\n(.*?)</script>", html, re.S)[-1]
    f = tmp_path / "app.js"
    f.write_text(js, encoding="utf-8")
    assert subprocess.run(["node", "--check", str(f)], capture_output=True).returncode == 0


def test_examtest_imports_without_playwright():
    from pincite import examtest

    assert callable(examtest.main)
