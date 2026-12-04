"""Group test entry point: python tests/run_all.py

Runs, from the repository root, without a shell:
  1. final-app Node tests          node final-app/tests/run-tests.js
  2. final-app browser check       python final-app/tests/screenshot_examples.py <temp dir>
  3. P01 candidate tests           node test.js   (in candidates/P01/activity-renderer)
  4. P02 candidate browser tests   python candidates/P02/activity-diagram-renderer/tests/browser_smoke.py

Step 2 needs Chrome and Python Playwright; without Playwright it is reported as SKIPPED (not
passed) with the reason. Step 4 needs only Chrome or Edge. Exit code is non-zero if any
step that ran failed.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    with tempfile.TemporaryDirectory() as shots:
        steps = [
            ("final-app node tests", ["node", "final-app/tests/run-tests.js"], ROOT, False),
            ("final-app browser examples", [sys.executable, "final-app/tests/screenshot_examples.py", shots], ROOT, True),
            ("P01 candidate tests", ["node", "test.js"], ROOT / "candidates/P01/activity-renderer", False),
            # P02's smoke test drives installed Chrome/Edge directly; it does not need Playwright.
            ("P02 candidate browser tests", [sys.executable, "candidates/P02/activity-diagram-renderer/tests/browser_smoke.py"], ROOT, False),
        ]
        has_playwright = importlib.util.find_spec("playwright") is not None
        failed, skipped = [], []
        for name, cmd, cwd, browser in steps:
            print(f"== {name}: {' '.join(cmd)}", flush=True)
            if browser and not has_playwright:
                print("   -> SKIPPED: Python Playwright is not installed (pip install playwright; uses installed Chrome)")
                skipped.append(name)
                continue
            result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                    env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            lines = (result.stdout + result.stderr).strip().splitlines()
            for line in lines[-4:]:
                print("   " + line)
            status = "PASS" if result.returncode == 0 else f"FAIL (exit {result.returncode})"
            print(f"   -> {status}")
            if result.returncode:
                failed.append(name)
    if failed:
        print("FAILED: " + ", ".join(failed))
    elif skipped:
        print("PASSED, but SKIPPED (not verified here): " + ", ".join(skipped))
    else:
        print("ALL PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
