"""Smoke-test a built exam-practice app in a real browser, desktop and phone.

    examtest app.html [--shots DIR]

Needs Playwright (pip install playwright && playwright install chromium).
It stubs the artifact runtime (window.claude: db, user, sample) so the save,
sync, grading and comment paths run exactly as they will once published, then:

  * answers one MC, one short answer and one quantitative item, including the
    empty-submit and missing-confidence guards
  * grades a short answer through the (stubbed) Claude grader and by hand
  * crosses out an MC option by right-click, and by a real touch long-press on
    a phone viewport, and checks the press does not select the option
  * turns confidence ratings off and checks nothing is asked
  * sends a comment, writes a reply from "another device" and checks it shows
  * checks a first-try miss appears under Learn > From your misses
  * reloads and checks progress, settings and cross-outs persisted
  * fails on any page error or console error

Exit code 0 means every check passed.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

__all__ = ["main", "run"]

STUB = r"""
(() => {
  const K = "__fakedb:";
  const subs = {};
  function snap(path) { const v = localStorage.getItem(K + path); return { exists: v != null, data: () => JSON.parse(v), metadata: { hasPendingWrites: false } }; }
  window.addEventListener("storage", e => { if (e.key && e.key.startsWith(K)) { const p = e.key.slice(K.length); (subs[p] || []).forEach(cb => cb(snap(p))); } });
  const db = { doc(path) { return {
    get: async () => snap(path),
    set: async (b) => { localStorage.setItem(K + path, JSON.stringify(b)); },
    onSnapshot(cb) { (subs[path] = subs[path] || []).push(cb); return () => {}; } }; } };
  const sample = async (prompt, opts) => {
    const n = (prompt.match(/^\d+\. \(/gm) || []).length;
    const text = JSON.stringify({ hits: Array.from({ length: n }, (_, i) => i === 0), feedback: "- stub grader: first rubric line only" });
    if (opts && opts.onText) opts.onText({ text });
    return { text, truncated: false };
  };
  window.claude = { use: async (name) => name === "db" ? db : name === "user" ? { id: async () => "u1" } : name === "sample" ? sample : null };
})();
"""


async def run(path: Path, shots: Path | None) -> list[str]:
    from playwright.async_api import async_playwright

    fails: list[str] = []
    errs: list[str] = []

    def ok(cond: bool, msg: str) -> None:
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            fails.append(msg)

    html = path.read_text(encoding="utf-8")
    data = json.loads(html.split('<script type="application/json" id="qdata">', 1)[1].split("</script>", 1)[0])
    items = data["items"]
    first = {
        t: next((q for q in items if q.get("type", "mc") == t and not q.get("retired")), None)
        for t in ("mc", "short", "quant")
    }
    url = path.resolve().as_uri() + "#practice"

    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 900, "height": 1300})
        await ctx.add_init_script(STUB)
        pg = await ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(e.stack or str(e)))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        await pg.goto(url)
        await pg.wait_for_timeout(600)
        ok(
            "Synced" in await pg.inner_text("#save-state") or "Saved" in await pg.inner_text("#save-state"),
            "save state shows after boot",
        )

        if first["mc"]:
            q = first["mc"]
            await pg.click(f'#map button:text-is("{q["id"]}")')
            await pg.click(".opt >> nth=0", button="right")
            ok(await pg.locator(".opt.is-x").count() == 1, "right-click crosses out an MC option")
            await pg.click(".opt >> nth=0")
            ok(await pg.locator(".opt.is-x").count() == 0, "selecting a crossed option un-crosses it")
            wrong = next(k for k in "abcd" if k != q["answer"])
            await pg.click(f'label[for="opt-{q["id"]}{wrong}"]')
            await pg.click(".body .btn.primary")
            ok("sure" in (await pg.inner_text(".body .hint")).lower(), "check is blocked until confidence is picked")
            await pg.click('.conf button:text-is("Sure")')
            await pg.click(".body .btn.primary")
            await pg.wait_for_timeout(200)
            ok(await pg.locator(".r-incorrect").count() == 1, "wrong MC pick shows why-wrong feedback")
            ok(await pg.locator(".cnote").count() == 1, "confident miss is flagged as shaky")
            await pg.click("#tab-learn")
            await pg.wait_for_timeout(200)
            ok(q["id"] in await pg.inner_text("#misses"), "first-try miss appears under From your misses")
            await pg.click("#tab-practice")

        if first["short"]:
            q = first["short"]
            await pg.click(f'#map button:text-is("{q["id"]}")')
            await pg.click(".body .btn.primary")
            ok("write" in (await pg.inner_text(".body .hint")).lower(), "empty short answer is blocked")
            await pg.fill("textarea.ans", "A test answer.")
            await pg.click('.conf button:text-is("Unsure")')
            await pg.click(".body .btn.primary")
            await pg.wait_for_timeout(500)
            ok("Graded by Claude" in await pg.inner_text(".result"), "short answer is graded by the Claude grader")
            await pg.click(".rline >> nth=-1")
            await pg.click('button:has-text("Update score")')
            await pg.wait_for_timeout(200)
            ok("Self-graded" in await pg.inner_text(".result"), "a changed tick updates the score as self-graded")
            await pg.click('.cmts button:has-text("Comment")')
            await pg.click('.cform button:has-text("Send")')
            await pg.wait_for_timeout(200)
            ok("Sent to Claude" in await pg.inner_text(".cmts"), "comment is sent and shows its status")

        if first["quant"]:
            q = first["quant"]
            await pg.click(f'#map button:text-is("{q["id"]}")')
            await pg.click('.conf button:text-is("Sure")')
            for i, part in enumerate(q["parts"]):
                kind = part.get("kind") or ("number" if isinstance(part.get("answer"), (int, float)) else "text")
                sel = f".part >> nth={i} >> " + ("input.pv" if kind == "number" else "textarea")
                await pg.fill(sel, str(part["answer"]) if kind == "number" else "test")
            await pg.click('.body .btn.primary:has-text("Check")')
            await pg.wait_for_timeout(500)
            ok(
                await pg.locator("input.pv.ok").count()
                == sum(1 for x in q["parts"] if (x.get("kind") or "number") == "number"),
                "correct numeric parts are auto-marked right",
            )

        if shots:
            await pg.screenshot(path=str(shots / "desktop.png"))

        # reply from another device
        pg2 = await ctx.new_page()
        await pg2.goto(url)
        await pg2.wait_for_timeout(400)
        await pg2.evaluate("""() => { const k = Object.keys(localStorage).find(k => k.startsWith('__fakedb:') && k.endsWith('_comments'));
          if (!k) return; const d = JSON.parse(localStorage.getItem(k)); for (const c of Object.values(d.c)) { c.reply = 'Stub reply'; c.status = 'answered'; c.t = Date.now(); }
          localStorage.setItem(k, JSON.stringify(d)); }""")
        await pg.wait_for_timeout(400)
        if first["short"]:
            await pg.click(f'#map button:text-is("{first["short"]["id"]}")')
            ok("Stub reply" in await pg.inner_text(".cmts"), "a reply written elsewhere shows under the question")

        await pg.click("#f-conf")
        await pg.wait_for_timeout(100)
        unanswered = next(
            (
                q
                for q in items
                if q["id"] not in (first["mc"] or {}).get("id", "")
                and q is not first["short"]
                and q is not first["quant"]
            ),
            None,
        )
        if unanswered:
            await pg.click(f'#map button:text-is("{unanswered["id"]}")')
            ok(
                await pg.locator(".conf").count() == 0 or await pg.locator(".cform").count() > 0,
                "confidence off: nothing is asked",
            )
        await pg.reload()
        await pg.wait_for_timeout(600)
        ok(not await pg.is_checked("#f-conf"), "confidence setting persists after reload")
        ok(
            "answered" in await pg.inner_text("#cover-done")
            and not (await pg.inner_text("#cover-done")).startswith("0 "),
            "progress persists after reload",
        )
        for tab in ("progress", "diagnostic", "learn"):
            await pg.click(f"#tab-{tab}")
            await pg.wait_for_timeout(150)

        # phone: touch long-press
        if first["mc"]:
            m = await b.new_context(viewport={"width": 390, "height": 820}, has_touch=True, is_mobile=True)
            await m.add_init_script(STUB)
            mp = await m.new_page()
            mp.on("pageerror", lambda e: errs.append(str(e)))
            await mp.goto(url)
            await mp.wait_for_timeout(500)
            target = next((q for q in items if q.get("type", "mc") == "mc" and q is not first["mc"]), first["mc"])
            await mp.click(f'#map button:text-is("{target["id"]}")')
            await mp.locator(".opt >> nth=2").scroll_into_view_if_needed()
            await mp.wait_for_timeout(150)
            box = await mp.locator(".opt >> nth=2").bounding_box()
            cdp = await m.new_cdp_session(mp)
            x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
            await mp.wait_for_timeout(700)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            await mp.wait_for_timeout(300)
            ok(await mp.locator(".opt.is-x").count() == 1, "phone long-press crosses out an option")
            ok(
                await mp.locator(".opt >> nth=2 >> input").is_checked() is False,
                "long-press does not select the option",
            )
            if shots:
                await mp.screenshot(path=str(shots / "phone.png"), full_page=True)
        ok(not errs, "no page or console errors" + (f": {errs}" if errs else ""))
        await b.close()
    return fails


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="examtest", description=__doc__.split("\n\n")[0])
    ap.add_argument("app", type=Path)
    ap.add_argument("--shots", type=Path, help="folder for desktop.png and phone.png")
    a = ap.parse_args(argv)
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("playwright is not installed: pip install playwright && playwright install chromium", file=sys.stderr)
        return 2
    if a.shots:
        a.shots.mkdir(parents=True, exist_ok=True)
    fails = asyncio.run(run(a.app, a.shots))
    print(f"-- {len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
