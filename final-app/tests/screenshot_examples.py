"""Render every built-in example of final-app in Chrome and save PNG screenshots.

Usage: python final-app/tests/screenshot_examples.py [output_dir]
Default output: final-app/tests/screenshots/  (one PNG per example + gallery.png + summary.json)

Each example is rendered through the real page (index.html), so this also checks that the
browser build loads without console errors. Examples in the "Invalid input" group must fail
with a visible diagnostic; all others must produce an SVG.
"""
import functools
import http.server
import json
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parent.parent


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(APP)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def slug(text):
    return re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()[:60]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else APP / "tests" / "screenshots"
    out.mkdir(parents=True, exist_ok=True)
    httpd = serve()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    summary, failures = [], 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(f"{base}/index.html")
        page.wait_for_selector("#canvas svg, #diagnostic:not([hidden])")
        count = page.evaluate("PrettyAD.examples.length")
        for i in range(count):
            ex = page.evaluate(f"(() => {{ const e = PrettyAD.examples[{i}]; return {{name: e.name, category: e.category}}; }})()")
            page.select_option("#example", str(i))
            page.wait_for_timeout(120)
            expect_error = ex["category"].startswith("Invalid")
            svg = page.query_selector("#canvas svg")
            status = page.inner_text("#status").strip()
            diagnostic = page.inner_text("#diagnostic").strip() if page.is_visible("#diagnostic") else ""
            ok = (svg is None and bool(diagnostic)) if expect_error else svg is not None
            name = f"{i + 1:02d}-{slug(ex['name'])}.png"
            if svg:
                svg.screenshot(path=str(out / name))
            elif diagnostic:
                page.query_selector("#diagnostic").screenshot(path=str(out / name))
            summary.append({"example": ex["name"], "category": ex["category"], "ok": ok,
                            "expected_error": expect_error, "status": status, "diagnostic": diagnostic,
                            "screenshot": name})
            failures += 0 if ok else 1
            print(f"{'PASS' if ok else 'FAIL'} {ex['name']}: {(diagnostic or status).splitlines()[0] if (diagnostic or status) else ''}")
        page.goto(f"{base}/gallery.html")
        page.wait_for_selector("svg")
        page.query_selector("#gallery").screenshot(path=str(out / "gallery.png"))
        browser.close()
    httpd.shutdown()
    if errors:
        print("Console / page errors:", *errors, sep="\n  ")
        failures += len(errors)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(summary) - sum(1 for s in summary if not s['ok'])}/{len(summary)} examples as expected; screenshots in {out}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
