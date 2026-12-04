"""Group test entry point: python tests/run_all.py

Runs, from the repository root, without a shell:
  1. final-app Node tests          node final-app/tests/run-tests.js
  2. final-app browser check       python final-app/tests/screenshot_examples.py <temp dir>
  3. P01 candidate tests           node test.js   (in candidates/P01/activity-renderer)
  4. P02 candidate browser tests   python candidates/P02/activity-diagram-renderer/tests/browser_smoke.py

Browser checks need Chrome and Python Playwright. Exit code is non-zero if any step fails.
"""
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
            ("final-app node tests", ["node", "final-app/tests/run-tests.js"], ROOT),
            ("final-app browser examples", [sys.executable, "final-app/tests/screenshot_examples.py", shots], ROOT),
            ("P01 candidate tests", ["node", "test.js"], ROOT / "candidates/P01/activity-renderer"),
            ("P02 candidate browser tests", [sys.executable, "candidates/P02/activity-diagram-renderer/tests/browser_smoke.py"], ROOT),
        ]
        failed = []
        for name, cmd, cwd in steps:
            print(f"== {name}: {' '.join(cmd)}", flush=True)
            result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                    env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            lines = (result.stdout + result.stderr).strip().splitlines()
            for line in lines[-4:]:
                print("   " + line)
            status = "PASS" if result.returncode == 0 else f"FAIL (exit {result.returncode})"
            print(f"   -> {status}")
            if result.returncode:
                failed.append(name)
    print("ALL PASSED" if not failed else "FAILED: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
