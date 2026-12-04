"""Screenshots for comparison/three-groups.md.

Usage:
  git clone https://github.com/frankgdi/activity-diagram <dir>/activity-diagram
  git clone https://github.com/Alan0920/process-algebra-activity-diagram <dir>/process-algebra-activity-diagram
  python comparison/capture_three_groups.py <dir>

Writes, under comparison/screenshots/:
  frank/<case>.png, alan/<case>.png   the shared cases of tests/shared-cases.json in each tool
  frank/own-<nn>.png, alan/own-<name>.png   some of their own examples, in their own tool
  interop/<key>.png                   final-app drawing frankgdi's positioned JSON (src/interop.js)
  three-groups-results.json           status text of every run and the commits used

The other groups' pages are only opened in the browser; their code is not run in Node.
Our screenshots of the shared cases are in screenshots/final/ (comparison/capture.py).
"""
import functools
import http.server
import json
import subprocess
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "comparison" / "screenshots"
CASES = json.loads((ROOT / "tests" / "shared-cases.json").read_text(encoding="utf-8"))["cases"]
FRANK_OWN = ["02", "04", "08", "09", "10", "13", "15"]
ALAN_OWN = ["sequential", "alternative", "parallel", "swimlanes", "advanced"]


def serve(directory):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(directory)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{httpd.server_address[1]}"


def commit(path):
    return subprocess.run(["git", "-C", str(path), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def frank_meta(meta):
    """Our shared-case definitions use "kind"; frankgdi's tool reads "type"."""
    out = {}
    for key, value in (meta or {}).items():
        if isinstance(value, dict):
            value = dict(value)
            if "kind" in value:
                value["type"] = value.pop("kind")
        out[key] = value
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    others = Path(sys.argv[1]).resolve()
    frank, alan = others / "activity-diagram", others / "process-algebra-activity-diagram"
    results = {"commits": {"frankgdi/activity-diagram": commit(frank), "Alan0920/process-algebra-activity-diagram": commit(alan),
                           "this repository": commit(ROOT)}, "runs": {}}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1500, "height": 1100})
        errors = []
        page.on("pageerror", lambda e: errors.append(f"{page.url}: {e}"))

        d = OUT / "frank"; d.mkdir(parents=True, exist_ok=True)
        page.goto(serve(frank) + "/index.html"); page.wait_for_timeout(500)
        for case in CASES:
            page.fill("#source", case["pa"])
            page.fill("#metadata", json.dumps(frank_meta(case.get("p02")), ensure_ascii=False))
            page.click("#render"); page.wait_for_timeout(300)
            page.query_selector("#diagram").screenshot(path=str(d / f"{case['id']}.png"))
            results["runs"][f"frank/{case['id']}"] = page.inner_text("#status").strip()
        options = page.eval_on_selector_all("#example option", "os => os.map(o => [o.value, o.textContent])")
        for value, title in options:
            if title[:2] not in FRANK_OWN:
                continue
            page.select_option("#example", value); page.wait_for_timeout(200)
            page.click("#render"); page.wait_for_timeout(300)
            page.query_selector("#diagram").screenshot(path=str(d / f"own-{title[:2]}.png"))
            results["runs"][f"frank/own {title}"] = page.inner_text("#status").strip()

        d = OUT / "alan"; d.mkdir(parents=True, exist_ok=True)
        page.goto(serve(alan) + "/index.html"); page.wait_for_timeout(500)
        for case in CASES:
            page.fill("#processInput", case["pa"]); page.click("#generateBtn"); page.wait_for_timeout(300)
            page.query_selector("#diagram").screenshot(path=str(d / f"{case['id']}.png"))
            results["runs"][f"alan/{case['id']}"] = page.inner_text("#parseResult").strip() or "(no message)"
        for name in ALAN_OWN:
            page.select_option("#testSelect", name); page.wait_for_timeout(500)
            page.query_selector("#diagram").screenshot(path=str(d / f"own-{name}.png"))
            results["runs"][f"alan/own {name}"] = page.inner_text("#parseResult").strip() or "(no message)"

        d = OUT / "interop"; d.mkdir(parents=True, exist_ok=True)
        page.goto((ROOT / "final-app" / "index.html").as_uri()); page.click("#mode-model")
        for key in page.eval_on_selector_all("#model-sample option", "os => os.map(o => o.value).filter(Boolean)"):
            page.select_option("#model-sample", key); page.click("#render"); page.wait_for_timeout(200)
            page.query_selector("#canvas svg").screenshot(path=str(d / f"{key}.png"))
            results["runs"][f"interop/{key}"] = page.inner_text("#status").strip()
        browser.close()
    results["page_errors"] = errors
    (OUT / "three-groups-results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    for key, value in results["runs"].items():
        print(f"{key:45s} {value.splitlines()[0] if value else ''}")
    print("page errors:", errors)


if __name__ == "__main__":
    main()
