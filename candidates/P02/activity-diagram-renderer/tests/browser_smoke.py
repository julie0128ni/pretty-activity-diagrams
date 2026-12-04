"""Run the candidate's browser tests in headless Chrome or Edge."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def find_browser():
    for name in ("chrome", "msedge", "chromium", "google-chrome"):
        executable = shutil.which(name)
        if executable:
            return executable
    for variable in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        directory = os.environ.get(variable)
        if directory:
            for relative in ("Google/Chrome/Application/chrome.exe",
                             "Microsoft/Edge/Application/msedge.exe"):
                executable = Path(directory) / relative
                if executable.is_file():
                    return str(executable)
    raise SystemExit("Install Chrome, Chromium or Edge to run the browser smoke test.")


def main():
    # The report contains symbols such as ©; keep printing it on non-UTF-8 consoles (e.g. cp950).
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    page = Path(__file__).resolve().with_name("smoke.html")
    with tempfile.TemporaryDirectory() as profile:
        result = subprocess.run(
            [find_browser(), "--headless", "--no-first-run",
             "--allow-file-access-from-files", f"--user-data-dir={profile}",
             "--dump-dom", page.as_uri()],
            capture_output=True, encoding="utf-8", errors="replace", timeout=60,
        )
    status = re.search(r'<html[^>]*data-result="(pass|fail)"', result.stdout)
    report = re.search(r'<pre id="out">(.*?)</pre>', result.stdout, re.DOTALL)
    if report:
        print(report.group(1))
    if result.returncode or not status:
        raise SystemExit(result.stderr or "Browser did not report a test result.")
    return int(status.group(1) != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
