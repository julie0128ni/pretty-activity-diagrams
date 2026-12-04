"""Render every shared test case in each candidate and save a screenshot.

Usage:  python comparison/capture.py [candidate ...]
Candidates: p01, p02, final (default: all three that exist).
Output:     comparison/screenshots/<candidate>/<case id>.png and results.json

Needs Python Playwright with a Chromium-family browser (installed Chrome is used).
The repository root is served over a local HTTP server because P01 uses ES modules.
"""
import functools
import http.server
import json
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CASES = json.loads((ROOT / "tests" / "shared-cases.json").read_text(encoding="utf-8"))["cases"]
OUT = ROOT / "comparison" / "screenshots"

CANDIDATES = {
    "p01": dict(page="candidates/P01/activity-renderer/index.html", source="#source", meta="#metadata",
                button="#render", status="#status", canvas="#canvas svg"),
    "p02": dict(page="candidates/P02/activity-diagram-renderer/index.html", source="#source", meta="#metadata",
                button="#generate", status="#message", canvas="#canvas svg"),
    "final": dict(page="final-app/index.html", source="#source", meta="#metadata",
                  button="#render", status="#status", canvas="#canvas svg"),
}


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def capture(page, base, name, cfg):
    results = []
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"{base}/{cfg['page']}")
    page.wait_for_timeout(400)
    for case in CASES:
        meta = case.get(name, case.get("p02"))
        page.fill(cfg["source"], case["pa"])
        page.fill(cfg["meta"], json.dumps(meta, ensure_ascii=False, indent=2))
        page.click(cfg["button"])
        page.wait_for_timeout(250)
        status = page.inner_text(cfg["status"]).strip()
        svg = page.query_selector(cfg["canvas"])
        shot = None
        if svg:
            shot = f"screenshots/{name}/{case['id']}.png"
            svg.screenshot(path=str(OUT.parent / shot))
        results.append(dict(id=case["id"], category=case["category"], rendered=bool(svg),
                            status=status[:400], screenshot=shot))
        print(f"{name:6} {case['id']:20} {'OK ' if svg else 'ERR'} {status.splitlines()[0][:90] if status else ''}")
    if errors:
        print(f"{name}: page errors: {errors}")
    return results


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    names = sys.argv[1:] or [n for n, c in CANDIDATES.items() if (ROOT / c["page"]).exists()]
    httpd = serve()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    summary_path = OUT / "results.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1500, "height": 1000}, device_scale_factor=1)
        for name in names:
            summary[name] = capture(page, base, name, CANDIDATES[name])
        browser.close()
    httpd.shutdown()
    OUT.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
