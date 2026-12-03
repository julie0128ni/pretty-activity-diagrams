#!/usr/bin/env python3
"""groupctl - deterministic collaboration helper for the Group Collaboration Protocol 0.1.

groupctl handles the mechanical facts and Git bookkeeping behind the human-facing
commands SYNC, PUB, INT, REV, TEST, STATUS and FINAL. Judgment (what to publish,
how to resolve a conflict, whether merged behavior makes sense) stays with the
human and their AI agent.

Design notes:
  * Events, membership files and finalization records are published by adding
    new files directly to the canonical branch on the remote. This is done with
    Git plumbing in a temporary index, so the user's working tree and current
    branch are never touched. Only files under .group/ are ever written this way.
  * Events are immutable: an existing event path is never overwritten.
  * Mutable local state (identity, last-seen events, pending integration) lives
    in .group/local/ and is never authoritative group state.

Standard library only. Run `python groupctl.py -h` for usage.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROTOCOL_VERSION = "0.1"
EVENTS_DIR = ".group/events"
MEMBERS_DIR = ".group/members"
FINAL_DIR = ".group/final"
LOCAL_DIR = ".group/local"
DEFAULT_ASSIGNMENT = ".group/assignment/assignment.md"

EVENT_TYPES = (
    "change_published", "finding", "question", "answer", "review", "test_result",
    "integration_result", "blocker", "final_candidate", "final_result",
)
VERDICTS = ("accept", "accept_with_changes", "reject", "needs_more_evidence")
AUTOMATED_RESULTS = ("pass", "fail", "partial", "not_available")
INTEGRATION_RESULTS = ("success", "failed", "needs_human")
CHECK_RESULTS = ("pass", "fail", "not_run", "not_applicable")
FINAL_STATUSES = ("completed", "completed_with_known_limitations")
COMMON_FIELDS = (
    "protocol_version", "event_id", "event_type", "group_id", "person_id",
    "created_at", "related_events",
)
TYPE_FIELDS = {
    "change_published": ("change_id", "branch", "commit", "summary", "files_changed",
                         "interface_changes", "tests_run", "known_issues",
                         "proposed_for_integration"),
    "finding": ("summary", "evidence"),
    "question": ("question_id", "text", "blocking"),
    "answer": ("question_id", "text"),
    "review": ("change_id", "verdict", "summary", "issues", "tests_run"),
    "test_result": ("scope", "commit", "commands", "automated_result", "passed",
                    "failed", "skipped", "human_checks_required", "summary"),
    "integration_result": ("change_id", "target_branch", "result", "merge_commit",
                           "conflicts", "conflict_resolution_summary", "verification",
                           "summary"),
    "blocker": ("summary", "requested_action"),
    # spec 03 sections 12-13 describe these fields only in prose; the names below are the
    # group's documented choice (Synthesis F3), shared with the P02/P03 candidates.
    "final_candidate": ("canonical_commit", "candidate_report_path", "test_evidence",
                        "known_issues"),
    "final_result": ("canonical_commit", "final_report_path", "test_evidence",
                     "known_limitations", "initiated_by"),
}

ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
TOPIC_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
EXIT_ATTENTION = 3  # the procedure stopped and needs the agent/human to act

SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"), "GitHub token"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "API secret key"),
    (re.compile(r"(?i)(password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*['\"][^'\"\s]{6,}['\"]"),
     "hard-coded credential"),
]
JUNK_RE = re.compile(
    r"(^|/)(__pycache__|node_modules|\.pytest_cache|\.venv|venv)/|(^|/)(\.DS_Store|Thumbs\.db|\.env)$"
    r"|\.(pyc|pyo|log|tmp|pem|key)$|(^|/)id_(rsa|ed25519)$"
)
MARKER_START = re.compile(r"^(<{7}|>{7})(\s|$)")
MARKER_MID = re.compile(r"^={7}\s*$")


class GroupError(Exception):
    """A refusal or failure that must be reported to the human/agent."""


# ---------------------------------------------------------------- small helpers

def warn(msg: str) -> None:
    print(f"warning: {msg}", file=sys.stderr)


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso_z(t: dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def short(commit: str | None) -> str:
    return (commit or "-")[:7]


def json_text(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except (OSError, ValueError) as e:
        raise GroupError(f"Cannot read {path}: {e}")


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json_text(obj), encoding="utf-8", newline="\n")


def bullets(items, empty="(none)") -> str:
    return "\n".join(f"- {i}" for i in items) if items else f"- {empty}"


# ---------------------------------------------------------------- git

def git_raw(*args, cwd=None, env=None, input_bytes=None, check=True) -> subprocess.CompletedProcess:
    p = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=cwd, env=env,
                       input=input_bytes, capture_output=True)
    if check and p.returncode != 0:
        msg = (p.stderr or p.stdout).decode("utf-8", "replace").strip()
        raise GroupError(f"git {' '.join(args)} failed:\n{msg}")
    return p


def git(*args, **kw) -> str:
    return git_raw(*args, **kw).stdout.decode("utf-8", "replace").strip()


def git_ok(*args, cwd=None) -> bool:
    return git_raw(*args, cwd=cwd, check=False).returncode == 0


def lines(text: str) -> list[str]:
    return [l for l in text.splitlines() if l.strip()]


def commit_exists(commit: str) -> bool:
    return bool(commit) and git_ok("cat-file", "-e", f"{commit}^{{commit}}")


def is_ancestor(commit: str, ref: str) -> bool | None:
    """True/False, or None when the commit is not available locally."""
    if not commit_exists(commit):
        return None
    return git_ok("merge-base", "--is-ancestor", commit, ref)


def same_code(a: str, b: str) -> bool:
    """True when two commits differ only inside .group/ (collaboration records)."""
    return git_ok("diff", "--quiet", a, b, "--", ".", ":(exclude).group")


def conflicted_files() -> list[str]:
    return lines(git("diff", "--name-only", "--diff-filter=U"))


def scan_markers(root: Path | None = None) -> list[tuple[str, int, str]]:
    """Find leftover conflict markers in tracked (and conflicted) files."""
    root = root or Path.cwd()
    found = []
    for rel in lines(git("ls-files", cwd=root)):
        path = root / rel
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:8000]:
            continue
        text = data.decode("utf-8", "replace").splitlines()
        hits = [(n, l) for n, l in enumerate(text, 1) if MARKER_START.match(l)]
        if hits:
            hits += [(n, l) for n, l in enumerate(text, 1) if MARKER_MID.match(l)]
            found += [(rel, n, l) for n, l in sorted(hits)]
    return found


@contextlib.contextmanager
def checkout_at(commit: str):
    """Temporary detached worktree, so tests never disturb the user's work."""
    parent = Path(tempfile.mkdtemp(prefix="groupctl-"))
    path = parent / "wt"
    git("worktree", "add", "--detach", str(path), commit)
    try:
        yield path
    finally:
        git_raw("worktree", "remove", "--force", str(path), check=False)
        shutil.rmtree(parent, ignore_errors=True)
        git_raw("worktree", "prune", check=False)


# ---------------------------------------------------------------- repository context

class Repo:
    def __init__(self):
        try:
            top = git("rev-parse", "--show-toplevel")
        except GroupError:
            raise GroupError("Not inside a Git repository.")
        self.root = Path(top)
        os.chdir(self.root)
        self.local = self.root / LOCAL_DIR
        self.config = read_json(self.local / "config.json", {})
        self.state = read_json(self.local / "state.json", {})
        self._group = None

    @property
    def group(self) -> dict:
        if self._group is None:
            path = self.root / ".group" / "group.json"
            if not path.exists():
                raise GroupError("No .group/group.json here. Run `groupctl init` once per group, "
                                 "or merge the canonical branch into this branch.")
            g = read_json(path, {})
            missing = [f for f in ("protocol_version", "group_id", "canonical_branch",
                                   "assignment_file") if f not in g]
            if missing:
                raise GroupError(f".group/group.json is missing required fields: {missing}")
            self._group = g
        return self._group

    @property
    def remote(self) -> str:
        return self.config.get("remote", "origin")

    @property
    def canonical(self) -> str:
        return self.group["canonical_branch"]

    @property
    def canonical_ref(self) -> str:
        return f"refs/remotes/{self.remote}/{self.canonical}"

    @property
    def person_id(self) -> str:
        pid = self.config.get("person_id")
        if not pid:
            raise GroupError("No identity set for this clone (identity is local and is not pushed, so every new clone "
                             "needs it once).\n"
                             "  Already a member? Run `groupctl join <your person_id>` - no --name needed, nothing is published.\n"
                             "  New member?       Run `groupctl join <person_id> --name <display name>`.\n"
                             "  Check the existing ids in .group/members/ first; a mistyped new id creates a new member.")
        return pid

    def save_config(self):
        write_json(self.local / "config.json", self.config)

    def save_state(self):
        write_json(self.local / "state.json", self.state)

    def fetch(self, all_refs=False):
        args = ["fetch", self.remote, "--prune"] + (["--tags"] if all_refs else [])
        git(*args)

    def canonical_commit(self) -> str:
        p = git_raw("rev-parse", "--verify", "-q", self.canonical_ref, check=False)
        if p.returncode != 0:
            raise GroupError(f"{self.remote}/{self.canonical} not found. Has the canonical branch been pushed?")
        return p.stdout.decode().strip()

    def head(self) -> str:
        return git("rev-parse", "HEAD")

    def branch(self) -> str:
        return git_raw("symbolic-ref", "--short", "-q", "HEAD", check=False).stdout.decode().strip() or "(detached)"

    def dirty_files(self) -> list[str]:
        return [l for l in git("status", "--porcelain").splitlines() if l.strip()]

    def merge_in_progress(self) -> bool:
        return git_ok("rev-parse", "-q", "--verify", "MERGE_HEAD")

    def ahead_behind(self) -> tuple[int, int]:
        a, b = git("rev-list", "--left-right", "--count", f"HEAD...{self.canonical_ref}").split()
        return int(a), int(b)

    def show(self, path: str, ref: str | None = None) -> str | None:
        p = git_raw("show", f"{ref or self.canonical_ref}:{path}", check=False)
        return p.stdout.decode("utf-8", "replace") if p.returncode == 0 else None

    def mark_seen(self, event_ids):
        seen = set(self.state.get("seen_events", []))
        seen.update(event_ids)
        self.state["seen_events"] = sorted(seen)
        self.save_state()


# ---------------------------------------------------------------- events

def validate_event(ev: dict) -> list[str]:
    problems = [f"missing field {f}" for f in COMMON_FIELDS if f not in ev]
    etype = ev.get("event_type")
    if etype not in EVENT_TYPES:
        return problems + [f"unknown event_type {etype!r}"]
    problems += [f"missing field {f}" for f in TYPE_FIELDS[etype] if f not in ev]
    allowed = {"review": ("verdict", VERDICTS), "test_result": ("automated_result", AUTOMATED_RESULTS),
               "integration_result": ("result", INTEGRATION_RESULTS)}
    if etype in allowed:
        field, values = allowed[etype]
        if field in ev and ev[field] not in values:
            problems.append(f"{field} must be one of {values}")
    return problems


def load_events(repo: Repo, ref: str | None = None) -> list[dict]:
    """Published events = event files on the remote canonical branch."""
    ref = ref or repo.canonical_ref
    names = [n for n in lines(git("ls-tree", "-r", "--name-only", ref, "--", EVENTS_DIR))
             if n.endswith(".json")]
    if not names:
        return []
    data = git_raw("cat-file", "--batch",
                   input_bytes="".join(f"{ref}:{n}\n" for n in names).encode("utf-8")).stdout
    added = git("log", "--reverse", "--topo-order", "--format=", "--name-only", "--diff-filter=A", ref, "--", EVENTS_DIR)
    order = {}
    for n in lines(added):
        order.setdefault(n, len(order))
    events, pos = [], 0
    for name in names:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].split()
        pos = nl + 1
        if len(header) < 3:
            continue
        size = int(header[2])
        blob = data[pos:pos + size]
        pos += size + 1
        try:
            ev = json.loads(blob.decode("utf-8"))
        except ValueError:
            warn(f"skipping unreadable event file {name}")
            continue
        problems = validate_event(ev)
        if problems:
            warn(f"{name} does not follow the event contract: {'; '.join(problems)}")
        ev_order = order.get(name, len(order))
        events.append((ev_order, ev.get("created_at", ""), ev))
    # Publication order on the canonical branch is authoritative; clocks on different machines are not.
    events.sort(key=lambda t: (t[0], t[1]))
    return [ev for _, _, ev in events]


def new_event(repo: Repo, event_type: str, related=(), **fields) -> dict:
    now = utc_now()
    me = repo.person_id
    ev = {
        "protocol_version": PROTOCOL_VERSION,
        "event_id": f"E-{now:%Y%m%dT%H%M%SZ}-{me}-{secrets.token_hex(2)}",
        "event_type": event_type,
        "group_id": repo.group["group_id"],
        "person_id": me,
        "created_at": iso_z(now),
        "related_events": list(related),
    }
    ev.update(fields)
    problems = validate_event(ev)
    if problems:
        raise GroupError(f"internal error, invalid {event_type} event: {problems}")
    return ev


def commit_to_canonical(repo: Repo, build, attempts: int = 5):
    """Add files to the remote canonical branch without touching the working tree.

    `build(events, base)` returns (files, message, result). It is re-run after a lost
    push race, so sequential IDs such as C-<n> stay unique across the group.
    """
    for _ in range(attempts):
        repo.fetch()
        base = repo.canonical_commit()
        files, message, result = build(load_events(repo), base)
        fd, index_path = tempfile.mkstemp(prefix="groupctl-index-")
        os.close(fd)
        os.unlink(index_path)
        env = {**os.environ, "GIT_INDEX_FILE": index_path}
        try:
            git("read-tree", base, env=env)
            for path, content in files.items():
                if not path.startswith(".group/"):
                    raise GroupError(f"refusing to publish {path}: only .group/ records go straight to canonical")
                if path.startswith(EVENTS_DIR + "/") and git_ok("cat-file", "-e", f"{base}:{path}"):
                    raise GroupError(f"{path} already exists; events are immutable")
                blob = git("hash-object", "-w", "--stdin", input_bytes=content.encode("utf-8"))
                git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=env)
            tree = git("write-tree", env=env)
        finally:
            if os.path.exists(index_path):
                os.unlink(index_path)
        commit = git("commit-tree", tree, "-p", base, "-m", message)
        push = git_raw("push", repo.remote, f"{commit}:refs/heads/{repo.canonical}", check=False)
        if push.returncode == 0:
            git("update-ref", repo.canonical_ref, commit)
            return result, commit
        err = push.stderr.decode("utf-8", "replace")
        if not any(s in err for s in ("rejected", "fetch first", "non-fast-forward", "cannot lock ref")):
            raise GroupError(f"Push to {repo.remote}/{repo.canonical} failed:\n{err.strip()}")
    raise GroupError("Gave up after repeated push races on the canonical branch; try again.")


def publish_event(repo: Repo, make) -> dict:
    """`make(events)` returns (event, extra_files)."""
    def build(events, base):
        ev, extra = make(events)
        broken = relation_problems(events, [ev])
        if broken:
            raise GroupError("Refusing to publish an event with broken references:\n  " + "\n  ".join(broken))
        label =ev.get("change_id") or ev.get("question_id") or ""
        msg = f"groupctl: {ev['event_type']} {label} by {ev['person_id']}".replace("  ", " ")
        files = {f"{EVENTS_DIR}/{ev['event_id']}.json": json_text(ev), **extra}
        return files, f"{msg}\n\nEvent: {ev['event_id']}", ev
    ev, commit = commit_to_canonical(repo, build)
    repo.mark_seen([ev["event_id"]])
    print(f"Published {ev['event_type']} event {ev['event_id']}")
    print(f"  -> {repo.remote}/{repo.canonical} @ {short(commit)}")
    return ev


def next_seq(events, event_type: str, field: str, prefix: str) -> str:
    n = 0
    for e in events:
        if e.get("event_type") == event_type:
            m = re.fullmatch(prefix + r"-(\d+)", str(e.get(field, "")))
            if m:
                n = max(n, int(m.group(1)))
    return f"{prefix}-{n + 1}"


def of_type(events, *types):
    return [e for e in events if e.get("event_type") in types]


def list_changes(events) -> list[dict]:
    return of_type(events, "change_published")


def find_change(events, change_id: str) -> dict:
    for e in list_changes(events):
        if e.get("change_id") == change_id:
            return e
    known = ", ".join(e["change_id"] for e in list_changes(events)) or "none"
    raise GroupError(f"No published change {change_id}. Known changes: {known}. (Did you SYNC?)")


def open_blockers(events) -> list[dict]:
    resolved = {r for e in events for r in e.get("resolves", [])}
    return [b for b in of_type(events, "blocker") if b["event_id"] not in resolved]


def open_blocking_questions(events) -> list[dict]:
    answered = {a.get("question_id") for a in of_type(events, "answer")}
    return [q for q in of_type(events, "question") if q.get("blocking") and q.get("question_id") not in answered]


def change_disposition(events) -> dict[str, str]:
    """change_id -> why it must not count as accepted work, even if its commit is an ancestor.

    A superseded change's commit usually IS in the history of its replacement, so
    "commit is an ancestor of main" alone would wrongly report it as integrated (Synthesis F1).
    """
    reviews = of_type(events, "review")
    out = {}
    for c in list_changes(events):
        old = c.get("supersedes_change_id")
        if old:
            out[old] = f"superseded by {c['change_id']}"
    for c in list_changes(events):
        verdicts = [r["verdict"] for r in reviews if r.get("change_id") == c["change_id"]]
        if c["change_id"] not in out and verdicts and verdicts[-1] == "reject":
            out[c["change_id"]] = "rejected in review"
    return out


def integrity_problems(repo: Repo, ref: str | None = None) -> list[str]:
    """Event-integrity problems on `ref` (default canonical): modified/deleted/renamed event files
    in history, unreadable or invalid events, file name != event_id, duplicate ids, and the same
    event path with different content on another remote branch (Synthesis M3)."""
    ref = ref or repo.canonical_ref
    problems = []
    status = None
    # --full-history -m: plain `git log` omits merge diffs, so an event rewritten only inside a
    # merge commit would go unnoticed. -m diffs every merge against each of its parents.
    for l in git("log", ref, "--full-history", "-m", "--format=commit %h", "--name-status", "--diff-filter=MDR",
                 "--", EVENTS_DIR).splitlines():
        if l.startswith("commit "):
            status = l.split()[1]
        elif l.strip():
            kind, *paths = l.split("\t")
            what = {"M": "modified", "D": "deleted", "R": "renamed"}.get(kind[:1], kind)
            problems.append(f"event file {what} in history (commit {status}): {' -> '.join(paths)}")
    blobs, ids, parsed = {}, {}, []
    for l in lines(git("ls-tree", "-r", ref, "--", EVENTS_DIR)):
        meta, path = l.split("\t", 1)
        if not path.endswith(".json"):
            continue
        blobs[path] = meta.split()[2]
        raw = git_raw("cat-file", "-p", blobs[path]).stdout
        try:
            ev = json.loads(raw.decode("utf-8"))
        except ValueError:
            problems.append(f"{path}: not valid JSON")
            continue
        if not isinstance(ev, dict):
            problems.append(f"{path}: not a JSON object")
            continue
        eid = ev.get("event_id")
        if Path(path).stem != eid:
            problems.append(f"{path}: file name does not match event_id {eid!r}")
        if eid in ids:
            problems.append(f"duplicate event_id {eid} in {ids[eid]} and {path}")
        ids[eid] = path
        problems += [f"{path}: {p}" for p in validate_event(ev)]
        parsed.append(ev)
    problems += relation_problems(parsed)
    for other in lines(git("for-each-ref", "--format=%(refname)", f"refs/remotes/{repo.remote}")):
        if other in (ref, f"refs/remotes/{repo.remote}/HEAD"):
            continue
        for l in lines(git("ls-tree", "-r", other, "--", EVENTS_DIR)):
            meta, path = l.split("\t", 1)
            if path in blobs and meta.split()[2] != blobs[path]:
                problems.append(f"{path}: different content on {other.split('/', 3)[-1]} than on canonical")
    return problems


def relation_problems(events: list[dict], new: list[dict] | None = None) -> list[str]:
    """References between events that point nowhere: related_events, answers, resolved blockers,
    superseded changes and change ids of reviews/integrations/tests, plus reference cycles.
    With `new`, only the new events are checked (against `events` + `new`)."""
    everything = events + (new or [])
    by_id = {e.get("event_id"): e for e in everything if isinstance(e, dict)}
    questions = {e.get("question_id") for e in everything if e.get("event_type") == "question"}
    changes = {e.get("change_id") for e in everything if e.get("event_type") == "change_published"}
    problems = []
    for e in (new if new is not None else everything):
        eid = e.get("event_id")
        rel = e.get("related_events") if isinstance(e.get("related_events"), list) else []
        for r in rel:
            if r == eid:
                problems.append(f"{eid}: related_events refers to itself")
            elif r not in by_id:
                problems.append(f"{eid}: unknown related event {r}")
        if e.get("event_type") == "answer" and e.get("question_id") not in questions:
            problems.append(f"{eid}: answers unknown question {e.get('question_id')}")
        for b in e.get("resolves", []) or []:
            if by_id.get(b, {}).get("event_type") != "blocker":
                problems.append(f"{eid}: resolves {b}, which is not a published blocker")
        old = e.get("supersedes_change_id")
        if old and (old not in changes or old == e.get("change_id")):
            problems.append(f"{eid}: supersedes unknown change {old}")
        if e.get("event_type") in ("review", "integration_result") and e.get("change_id") not in changes:
            problems.append(f"{eid}: {e['event_type']} of unknown change {e.get('change_id')}")
        if e.get("event_type") == "test_result" and e.get("change_id") and e["change_id"] not in changes:
            problems.append(f"{eid}: test_result of unknown change {e['change_id']}")
    if new is not None:  # an existing cycle must not block publishing the event that explains it
        return problems
    # cycles in related_events (each event should only point to earlier ones)
    state = {}
    def visit(node, path):
        state[node] = 1
        for r in by_id.get(node, {}).get("related_events", []) or []:
            if r in by_id and r != node:
                if state.get(r) == 1:
                    problems.append(f"related_events cycle: {' -> '.join(path + [r])}")
                elif not state.get(r):
                    visit(r, path + [r])
        state[node] = 2
    for node in list(by_id):
        if not state.get(node):
            visit(node, [node])
    return problems


def require_integrity(repo: Repo, action: str):
    problems = integrity_problems(repo)
    if problems:
        raise GroupError(f"{action} is blocked until event integrity is resolved:\n  " + "\n  ".join(problems) +
                         "\nRun `groupctl validate` for the full report. Never edit published events; "
                         "publish a finding/blocker that explains and corrects the problem.")


def warn_integrity(repo: Repo):
    problems = integrity_problems(repo)
    if problems:
        warn(f"{len(problems)} event-integrity problem(s); INT success and FINAL are blocked. "
             "Run `groupctl validate`.")


def test_evidence_problem(repo: Repo, head: str) -> str | None:
    """Why the last local `test run` is NOT passing evidence for commit `head` (None = it is)."""
    last = repo.state.get("last_test")
    configured = repo.group.get("test_commands", [])
    if not last or last.get("commit") != head:
        return f"no `groupctl test run` recorded for {short(head)}"
    if last.get("scope") != "current_branch" or last.get("uncommitted_changes"):
        return "the last test run was not on a clean checkout of this exact commit"
    if not last.get("commands"):
        return "the last test run executed no commands"
    missing = [c for c in configured if c not in last["commands"]]
    if missing:
        return f"the last test run did not include the configured test command(s): {missing}"
    if last.get("automated_result") != "pass":
        return f"the last test run on {short(head)} FAILED ({last.get('automated_result')})"
    return None


def describe(ev: dict) -> str:
    t, p = ev.get("event_type"), ev.get("person_id")
    if t == "change_published":
        return f"{ev.get('change_id')} published by {p}: {ev.get('summary')} [{ev.get('branch')} @ {short(ev.get('commit'))}]"
    if t == "review":
        return f"review of {ev.get('change_id')} by {p}: {ev.get('verdict')} - {ev.get('summary')}"
    if t == "test_result":
        return (f"test_result by {p}: {ev.get('automated_result')} on {short(ev.get('commit'))} "
                f"({ev.get('scope')}; passed={ev.get('passed')} failed={ev.get('failed')} skipped={ev.get('skipped')})")
    if t == "integration_result":
        return f"integration of {ev.get('change_id')} into {ev.get('target_branch')} by {p}: {ev.get('result')} - {ev.get('summary')}"
    if t == "blocker":
        return f"BLOCKER by {p}: {ev.get('summary')} (requested: {ev.get('requested_action')})"
    if t == "question":
        return f"question {ev.get('question_id')} by {p}{' [BLOCKING]' if ev.get('blocking') else ''}: {ev.get('text')}"
    if t == "answer":
        return f"answer to {ev.get('question_id')} by {p}: {ev.get('text')}"
    if t == "finding":
        return f"finding by {p}: {ev.get('summary')}"
    if t == "final_candidate":
        return f"FINAL candidate by {p} for canonical {short(ev.get('canonical_commit'))}"
    if t == "final_result":
        return f"FINAL result by {p}: canonical {short(ev.get('canonical_commit'))} ({ev.get('status', '')})"
    return f"{t} by {p}"


def print_events(events, indent="  "):
    for e in events:
        print(f"{indent}{describe(e)}")
        print(f"{indent}  id: {e['event_id']}")


def load_members(repo: Repo) -> dict[str, dict]:
    members = {}
    for name in lines(git("ls-tree", "-r", "--name-only", repo.canonical_ref, "--", MEMBERS_DIR)):
        if name.endswith(".json"):
            try:
                m = json.loads(repo.show(name) or "{}")
                members[m.get("person_id", Path(name).stem)] = m
            except ValueError:
                warn(f"unreadable member file {name}")
    return members


def my_files(repo: Repo) -> set[str]:
    files = set(lines(git_raw("diff", "--name-only", f"{repo.canonical_ref}...HEAD", check=False)
                      .stdout.decode("utf-8", "replace")))
    files.update(l[3:].split(" -> ")[-1] for l in repo.dirty_files())
    return files


# ---------------------------------------------------------------- init / identity

def install_text(path: Path, text: str, marker: str) -> bool:
    """Create the file, or append our section if it is not already there."""
    if path.exists():
        current = path.read_text(encoding="utf-8")
        if marker in current:
            return False
        text = current.rstrip("\n") + "\n\n" + text
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def cmd_init(args):
    try:
        root = Path(git("rev-parse", "--show-toplevel"))
    except GroupError:
        raise GroupError("Not inside a Git repository. Run `git init` or clone the group repository first.")
    os.chdir(root)
    if (root / ".group" / "group.json").exists():
        raise GroupError("This repository is already initialized (.group/group.json exists).")
    if not ID_RE.fullmatch(args.group_id):
        raise GroupError("group_id may contain only letters, digits, '-' and '_'.")
    branch = git_raw("symbolic-ref", "--short", "-q", "HEAD", check=False).stdout.decode().strip()
    if branch != args.canonical_branch:
        raise GroupError(f"Run init on the canonical branch '{args.canonical_branch}' (currently on '{branch}').")
    has_commits = git_ok("rev-parse", "-q", "--verify", "HEAD")
    if has_commits and not git_ok("diff", "--cached", "--quiet"):
        raise GroupError("You have staged changes. Commit or unstage them first so init commits only its own files.")

    group = {"protocol_version": PROTOCOL_VERSION, "group_id": args.group_id,
             "canonical_branch": args.canonical_branch, "assignment_file": DEFAULT_ASSIGNMENT}
    if args.test_command:
        group["test_commands"] = args.test_command
    write_json(root / ".group" / "group.json", group)
    assignment = root / DEFAULT_ASSIGNMENT
    assignment.parent.mkdir(parents=True, exist_ok=True)
    if args.assignment:
        shutil.copyfile(args.assignment, assignment)
    elif not assignment.exists():
        assignment.write_text(f"# Assignment for group {args.group_id}\n\nTODO: paste the group assignment here.\n",
                              encoding="utf-8", newline="\n")
    for d in ("members", "events", "final", "local"):
        keep = root / ".group" / d / ".gitkeep"
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.touch()
    paths = [".group/group.json", DEFAULT_ASSIGNMENT, ".group/members/.gitkeep", ".group/events/.gitkeep",
             ".group/final/.gitkeep", ".group/local/.gitkeep"]

    install_text(root / ".gitignore", "# groupctl local-only state\n.group/local/*\n!.group/local/.gitkeep\n",
                 ".group/local/*")
    paths.append(".gitignore")
    # Published records must keep their exact bytes; never let core.autocrlf rewrite them.
    install_text(root / ".gitattributes", "# groupctl: collaboration records are byte-exact\n.group/** -text\n",
                 ".group/** -text")
    paths.append(".gitattributes")

    here = Path(__file__).resolve()
    tool_target = root / "tools" / "groupctl.py"
    if here != tool_target.resolve():
        tool_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(here, tool_target)
    paths.append("tools/groupctl.py")

    skill = next((p for p in (here.parent / "agent" / "GROUP_COLLAB.md", here.parent.parent / "agent" / "GROUP_COLLAB.md")
                  if p.exists()), here.parent / "agent" / "GROUP_COLLAB.md")
    if args.no_agent_files:
        pass
    elif skill.exists():
        marker = "<!-- groupctl-agent-instructions -->"
        install_text(root / "AGENTS.md", skill.read_text(encoding="utf-8"), marker)
        install_text(root / "CLAUDE.md", "@AGENTS.md\n\nFollow the group collaboration instructions in AGENTS.md.\n",
                     "@AGENTS.md")
        install_text(root / "GEMINI.md", "@./AGENTS.md\n\nFollow the group collaboration instructions in AGENTS.md.\n",
                     "@./AGENTS.md")
        paths += ["AGENTS.md", "CLAUDE.md", "GEMINI.md"]
    else:
        warn(f"agent instruction file not found at {skill}; skipping AGENTS.md/CLAUDE.md/GEMINI.md")

    git("add", "--", *paths)
    git("commit", "-m", f"groupctl: initialize collaboration layer for group {args.group_id}")
    print(f"Initialized group {args.group_id} on branch {args.canonical_branch}.")
    remotes = lines(git("remote"))
    if args.no_push or not remotes:
        print("Not pushed. Push the canonical branch so teammates can clone it.")
    else:
        remote = "origin" if "origin" in remotes else remotes[0]
        git("push", "-u", remote, args.canonical_branch)
        print(f"Pushed to {remote}/{args.canonical_branch}.")
    print("Next: every member runs `python tools/groupctl.py join <person_id> --name <name>` in their own clone.")


def cmd_join(args):
    repo = Repo()
    if not ID_RE.fullmatch(args.person_id):
        raise GroupError("person_id may contain only letters, digits, '-' and '_'.")
    if args.remote:
        repo.config["remote"] = args.remote
    repo.config["person_id"] = args.person_id
    repo.save_config()
    path = f"{MEMBERS_DIR}/{args.person_id}.json"
    repo.fetch()
    existing = repo.show(path)
    if existing:
        name = json.loads(existing).get("display_name", "?")
        print(f"{args.person_id} ({name}) is already a member of {repo.group['group_id']}. Identity set for this clone.")
        return
    if not args.name:
        raise GroupError("New members need --name <display name>.")
    member = {"protocol_version": PROTOCOL_VERSION, "person_id": args.person_id, "display_name": args.name,
              "joined_at": dt.datetime.now().astimezone().replace(microsecond=0).isoformat()}

    def build(events, base):
        return {path: json_text(member)}, f"groupctl: {args.person_id} joins {repo.group['group_id']}", None
    commit_to_canonical(repo, build)
    print(f"Joined group {repo.group['group_id']} as {args.person_id} ({args.name}).")
    print(f"Next: `groupctl branch <topic>` creates your work branch people/{args.person_id}/<topic>.")


def cmd_whoami(args):
    repo = Repo()
    print(f"person_id:        {repo.person_id}")
    print(f"group_id:         {repo.group['group_id']}")
    print(f"canonical branch: {repo.remote}/{repo.canonical}")


def cmd_branch(args):
    repo = Repo()
    if not TOPIC_RE.fullmatch(args.topic):
        raise GroupError("topic may contain only letters, digits, '.', '-' and '_'.")
    name = f"people/{repo.person_id}/{args.topic}"
    if git_ok("rev-parse", "--verify", "-q", f"refs/heads/{name}"):
        git("switch", name)
        print(f"Switched to existing branch {name}.")
        return
    repo.fetch()
    git("switch", "--no-track", "-c", name, repo.canonical_ref)
    print(f"Created {name} from {repo.remote}/{repo.canonical} @ {short(repo.canonical_commit())}.")


# ---------------------------------------------------------------- STATUS / SYNC / events

def cmd_status(args):
    repo = Repo()
    me = repo.person_id
    if not args.no_fetch:
        repo.fetch()
    events = load_events(repo)
    branch, head = repo.branch(), repo.head()
    canon = repo.canonical_commit()
    ahead, behind = repo.ahead_behind()
    code_behind = int(git("rev-list", "--count", f"HEAD..{repo.canonical_ref}", "--", ".", ":(exclude).group"))
    dirty = repo.dirty_files()
    seen = set(repo.state.get("seen_events", []))
    unseen = [e for e in events if e["event_id"] not in seen]
    members = load_members(repo)
    warn_integrity(repo)

    print(f"Identity:   {me}({members.get(me, {}).get('display_name', 'not a member yet')}) in group {repo.group['group_id']}")
    print(f"Branch:     {branch} @ {short(head)} {git('log', '-1', '--format=%s')}")
    if repo.merge_in_progress():
        print(f"            MERGE IN PROGRESS - conflicted files: {conflicted_files() or 'none left (commit to finish)'}")
    print(f"Local:      {len(dirty)} uncommitted file(s)")
    for l in dirty[:10]:
        print(f"              {l}")
    print(f"Canonical:  {repo.remote}/{repo.canonical} @ {short(canon)}")
    print(f"Relation:   {ahead} commit(s) ahead, {behind} behind ({code_behind} of those change code)")
    print(f"New events: {len(unseen)} not yet seen (SYNC marks them seen)")
    print_events(unseen[-10:], indent="              ")

    mine = [c for c in list_changes(events) if c["person_id"] == me]
    if mine:
        print("Your published changes:")
        for c in mine:
            verdicts = [f"{r['verdict']} ({r['person_id']})" for r in of_type(events, "review")
                        if r.get("change_id") == c["change_id"]]
            state = "in canonical" if is_ancestor(c["commit"], repo.canonical_ref) else "not in canonical"
            print(f"  {c['change_id']} @ {short(c['commit'])}: {state}; reviews: {', '.join(verdicts) or 'none'}")
    tests = of_type(events, "test_result")
    if tests:
        print("Latest test results:")
        for t in tests[-3:]:
            tag = " <- your HEAD" if t.get("commit") == head else ""
            print(f"  {describe(t)}{tag}")
    blockers, questions = open_blockers(events), open_blocking_questions(events)
    if blockers or questions:
        print("Open blockers / blocking questions:")
        print_events(blockers + questions)
    pending = repo.state.get("pending_int")
    if pending:
        print(f"Pending integration: {pending['change_id']} into {pending['target_branch']} "
              f"(conflicts: {pending.get('conflicts') or 'none'}) - finish with `groupctl int record`")

    print("Suggested next action:")
    if repo.merge_in_progress():
        print("  Finish or abort the merge in progress.")
    elif pending:
        print(f"  Verify and record the integration of {pending['change_id']}.")
    elif unseen or code_behind:
        print("  SYNC - there is group activity you have not processed.")
    elif dirty:
        print("  Commit your work; PUB when it is a coherent contribution.")
    elif branch.startswith(f"people/{me}/") and ahead and not any(c["commit"] == head for c in mine):
        print("  PUB - your branch has commits that are not published.")
    else:
        print("  Nothing urgent. Continue working, or TEST / REV a teammate's change.")


def cmd_sync(args):
    repo = Repo()
    me = repo.person_id
    branch, head, dirty = repo.branch(), repo.head(), repo.dirty_files()
    print(f"Before sync: {branch} @ {short(head)}, {len(dirty)} uncommitted file(s)")
    repo.fetch(all_refs=True)
    events = load_events(repo)
    seen = set(repo.state.get("seen_events", []))
    new = [e for e in events if e["event_id"] not in seen]
    touched = my_files(repo)

    print(f"\nNew events since last sync: {len(new)}")
    for e in new:
        who = " (you)" if e["person_id"] == me else ""
        print(f"  {describe(e)}{who}")
        print(f"    id: {e['event_id']}")
        if e["event_type"] == "change_published":
            overlap = sorted(touched & set(e.get("files_changed", [])))
            if overlap:
                print(f"    !! touches files you changed: {', '.join(overlap)}")
            for ic in e.get("interface_changes", []):
                print(f"    !! interface change: {ic}")
            for ki in e.get("known_issues", []):
                print(f"    known issue: {ki}")

    ahead, behind = repo.ahead_behind()
    code_log = lines(git("log", "--oneline", f"HEAD..{repo.canonical_ref}", "--", ".", ":(exclude).group"))
    print(f"\nCanonical {repo.remote}/{repo.canonical} @ {short(repo.canonical_commit())}: "
          f"you are {ahead} ahead, {behind} behind")
    for l in code_log:
        print(f"  code commit not yet in your branch: {l}")

    status = 0
    if behind == 0:
        print("Your branch already contains the canonical state.")
    elif args.no_merge:
        print("Not merging canonical (--no-merge).")
    elif repo.merge_in_progress():
        print("Not merging: a merge is already in progress. Finish or abort it first.")
    elif dirty:
        print("Not merging canonical: you have uncommitted work. Commit (or stash) it, then SYNC again. "
              "Local work is never discarded.")
    else:
        p = git_raw("merge", "--no-edit", repo.canonical_ref, check=False)
        if p.returncode != 0:
            conflicts = conflicted_files()
            if not conflicts:
                raise GroupError(p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace"))
            print(f"CONFLICT while merging canonical into {branch}: {', '.join(conflicts)}")
            print("Resolve deliberately (inspect both sides), or `git merge --abort` to return to the previous state.")
            status = EXIT_ATTENTION
        else:
            print(f"Merged canonical into {branch}: now @ {short(repo.head())}.")
            if code_log:
                print("Code changed: run at least quick validation now (e.g. `groupctl test run`).")

    pending = [c for c in list_changes(events) if c["person_id"] != me and not is_ancestor(c["commit"], "HEAD")]
    if pending:
        print("\nPublished changes NOT in your branch (not integrated automatically; use INT or REV):")
        for c in pending:
            in_canon = is_ancestor(c["commit"], repo.canonical_ref)
            print(f"  {c['change_id']} by {c['person_id']}: {c['summary']}"
                  f"{' [in canonical]' if in_canon else ''}")
    blockers = open_blockers(events) + open_blocking_questions(events)
    if blockers:
        print("\nOpen blockers / blocking questions:")
        print_events(blockers)
    warn_integrity(repo)
    if not args.peek:
        repo.mark_seen(e["event_id"] for e in events)
    return status


def cmd_events(args):
    repo = Repo()
    if not args.no_fetch:
        repo.fetch()
    events = load_events(repo)
    if args.new:
        seen = set(repo.state.get("seen_events", []))
        events = [e for e in events if e["event_id"] not in seen]
    if args.type:
        events = [e for e in events if e["event_type"] == args.type]
    if args.change:
        events = [e for e in events if e.get("change_id") == args.change or e.get("blocking_change_id") == args.change]
    if args.person:
        events = [e for e in events if e["person_id"] == args.person]
    if args.limit:
        events = events[-args.limit:]
    if args.json:
        print(json_text(events), end="")
    else:
        print_events(events, indent="")
        print(f"({len(events)} event(s))")


def cmd_show(args):
    repo = Repo()
    repo.fetch()
    key = args.id
    for e in load_events(repo):
        if key in (e["event_id"], e.get("question_id")) or (e["event_type"] == "change_published" and e.get("change_id") == key):
            print(json_text(e), end="")
            return
    raise GroupError(f"No event, change or question with id {key}.")


# ---------------------------------------------------------------- PUB

def scan_diff(base: str) -> list[str]:
    problems = []
    for f in lines(git("diff", "--name-only", base, "HEAD")):
        if JUNK_RE.search(f):
            problems.append(f"{f}: looks like a secret, generated or junk file")
    current = None
    for l in git("diff", "--no-color", "-U0", base, "HEAD").splitlines():
        if l.startswith("+++ "):
            current = l[6:] if l.startswith("+++ b/") else l[4:]
            continue
        if not l.startswith("+"):
            continue
        added = l[1:]
        for rx, what in SECRET_PATTERNS:
            if rx.search(added):
                problems.append(f"{current}: possible {what}: {added.strip()[:80]}")
        if MARKER_START.match(added):
            problems.append(f"{current}: leftover conflict marker")
    return problems


def cmd_pub(args):
    repo = Repo()
    me = repo.person_id
    branch = repo.branch()
    if not branch.startswith(f"people/{me}/") and not args.allow_branch:
        raise GroupError(f"PUB publishes from your personal branch people/{me}/<topic>, but you are on '{branch}'. "
                         "Use `groupctl branch <topic>` (or --allow-branch if the group agreed otherwise).")
    if repo.merge_in_progress():
        raise GroupError("A merge is in progress. Finish or abort it before publishing.")
    dirty = repo.dirty_files()
    if dirty:
        raise GroupError("Uncommitted changes:\n  " + "\n  ".join(dirty) +
                         "\nCommit the coherent contribution first (groupctl does not guess what belongs to it), "
                         "or stash unrelated work.")
    repo.fetch()
    head = repo.head()
    base = git("merge-base", repo.canonical_ref, "HEAD")
    files = lines(git("diff", "--name-only", base, "HEAD"))
    if not files:
        raise GroupError("Nothing to publish: your branch has no changes relative to the canonical branch.")
    problems = scan_diff(base)
    if problems and not args.allow_suspicious:
        raise GroupError("Refusing to publish:\n  " + "\n  ".join(problems) +
                         "\nFix these, or re-run with --allow-suspicious after a human confirmed they are intended.")
    events = load_events(repo)
    for c in list_changes(events):
        if c.get("commit") == head and not args.supersedes:
            raise GroupError(f"Commit {short(head)} is already published as {c['change_id']}.")
    related = list(args.related)
    if args.supersedes:
        related.append(find_change(events, args.supersedes)["event_id"])

    # Synthesis M2: a declared --test string is context, not evidence. PUB needs a passing
    # `groupctl test run` on this exact clean commit (including every configured test command).
    known_issues = list(args.known_issue)
    problem = test_evidence_problem(repo, head)
    last = repo.state.get("last_test") or {}
    if problem and last.get("commit") == head and last.get("automated_result") == "fail":
        raise GroupError(f"Refusing to publish: {problem}.\nFix the code (or a genuinely wrong test, explained), "
                         "re-run `groupctl test run`, then PUB. A human exception cannot override failing tests.")
    if problem and not args.allow_untested:
        raise GroupError(f"Refusing to publish without test evidence: {problem}.\n"
                         "Run `groupctl test run` on this commit first. If tests are genuinely unavailable "
                         "(e.g. documentation only), ask the human and use --allow-untested \"<reason>\".")
    tests_run = list(args.test)
    if problem:
        known_issues.append(f"Published WITHOUT passing test evidence ({problem}); "
                            f"human-approved reason: {args.allow_untested}")
        warn("publishing without test evidence; the reason is recorded in known_issues.")
    else:
        tests_run += [c for c in last["commands"] if c not in tests_run]

    push = git_raw("push", "-u", repo.remote, f"HEAD:refs/heads/{branch}", check=False)
    if push.returncode != 0:
        raise GroupError(f"Could not push {branch} (groupctl never force-pushes):\n"
                         f"{push.stderr.decode('utf-8', 'replace').strip()}")

    def make(evs):
        fields = dict(change_id=next_seq(evs, "change_published", "change_id", "C"), branch=branch, commit=head,
                      summary=args.summary, files_changed=files, interface_changes=args.interface,
                      tests_run=tests_run, known_issues=known_issues,
                      proposed_for_integration=not args.not_for_integration)
        if args.supersedes:
            fields["supersedes_change_id"] = args.supersedes
        # optional field (spec 03 section 14): keeps the change's own diff reconstructible after it
        # is merged, when merge-base(canonical, commit) has become the commit itself.
        fields["base_commit"] = base
        if not problem:  # optional field (spec 03 section 14): the measured run behind tests_run
            fields["test_run"] = {k: last[k] for k in ("commit", "commands", "automated_result", "ran_at")}
        return new_event(repo, "change_published", related, **fields), {}
    ev = publish_event(repo, make)
    print(f"\nPUB complete: change {ev['change_id']} = {branch} @ {short(head)} ({len(files)} file(s)).")
    print(f"Teammates can now run `INT {ev['change_id']}` or `REV {ev['change_id']}`.")


# ---------------------------------------------------------------- changes / checks

def verify_change_refs(repo: Repo, ch: dict) -> list[str]:
    commit, branch = ch.get("commit", ""), ch.get("branch", "")
    if not commit_exists(commit):
        raise GroupError(f"{ch['change_id']}: commit {commit} is not available after fetch. "
                         f"Was {branch} pushed (or force-pushed away)? Ask {ch['person_id']}.")
    notes = []
    remote_branch = f"refs/remotes/{repo.remote}/{branch}"
    if not git_ok("rev-parse", "--verify", "-q", remote_branch):
        notes.append(f"branch {branch} no longer exists on {repo.remote} (commit is still available)")
    elif not git_ok("merge-base", "--is-ancestor", commit, remote_branch):
        notes.append(f"branch {branch} no longer contains {short(commit)} (history was rewritten?)")
    elif git("rev-parse", remote_branch) != git("rev-parse", commit):
        notes.append(f"branch {branch} has moved on past the published commit; INT uses the published commit")
    return notes


def cmd_change_list(args):
    repo = Repo()
    repo.fetch(all_refs=True)
    events = load_events(repo)
    changes = list_changes(events)
    disposition = change_disposition(events)
    if not changes:
        print("No published changes yet.")
    for c in changes:
        in_canon = is_ancestor(c["commit"], repo.canonical_ref)
        in_head = is_ancestor(c["commit"], "HEAD")
        reviews = [f"{r['verdict']}/{r['person_id']}" for r in of_type(events, "review") if r.get("change_id") == c["change_id"]]
        ints = [f"{i['result']}->{i['target_branch']}" for i in of_type(events, "integration_result")
                if i.get("change_id") == c["change_id"]]
        where = "missing commit" if in_canon is None else ("canonical" if in_canon else ("your branch" if in_head else "separate"))
        if c["change_id"] in disposition:  # F1: history-only, not accepted work
            where = f"{disposition[c['change_id']]}; " + ("commit in canonical history" if in_canon else "not in canonical")
        print(f"{c['change_id']:<6} {c['person_id']:<6} {short(c['commit'])} [{where}] {c['summary']}")
        print(f"       reviews: {', '.join(reviews) or '-'}   integrations: {', '.join(ints) or '-'}")


def change_base(repo: Repo, events, ch: dict) -> tuple[str, str]:
    """The commit a change's contribution is measured from, and how it was determined.

    merge-base(canonical, commit) is only right before integration: afterwards it IS the
    change commit and the diff is empty. PUB therefore records base_commit (optional field);
    older events are reconstructed from the integration merge's first parent.
    """
    commit = ch["commit"]
    recorded = ch.get("base_commit")
    if recorded and commit_exists(recorded) and is_ancestor(recorded, commit):
        return recorded, "published base_commit"
    if recorded:
        warn(f"{ch['change_id']}: recorded base_commit {short(recorded)} is unusable; falling back.")
    mb = git("merge-base", repo.canonical_ref, commit)
    if mb != commit:
        return mb, "canonical merge-base"
    for i in reversed(of_type(events, "integration_result")):
        mc = i.get("merge_commit")
        if i.get("change_id") == ch["change_id"] and mc and commit_exists(mc) and git_ok("rev-parse", "-q", "--verify", f"{mc}^2"):
            base = git("merge-base", f"{mc}^1", commit)
            if base != commit:
                warn(f"{ch['change_id']} has no base_commit (older event); base reconstructed from "
                     f"integration merge {short(mc)}.")
                return base, f"base reconstructed from integration merge {short(mc)} ->"
    if git_ok("rev-parse", "-q", "--verify", f"{commit}^"):
        warn(f"{ch['change_id']} has no base_commit and no usable integration merge; showing only its last commit. "
             "Earlier commits of a multi-commit change are not included.")
        return git("rev-parse", f"{commit}^"), "parent of the change commit (LEGACY FALLBACK)"
    return mb, "canonical merge-base"


def cmd_change_show(args):
    repo = Repo()
    repo.fetch(all_refs=True)
    events = load_events(repo)
    ch = find_change(events, args.change_id)
    notes = verify_change_refs(repo, ch)
    print(json_text(ch), end="")
    for n in notes:
        print(f"note: {n}")
    print(f"in canonical: {is_ancestor(ch['commit'], repo.canonical_ref)}   in your HEAD: {is_ancestor(ch['commit'], 'HEAD')}")
    base, how = change_base(repo, events, ch)
    print(f"\nActual diff vs {how} {short(base)} (the diff is authoritative, the summary is context):")
    print(git("diff", "--stat", base, ch["commit"]))
    if args.diff:
        print(git("diff", base, ch["commit"]))
    related = [e for e in events if e.get("change_id") == args.change_id and e is not ch]
    if related:
        print("\nRelated events:")
        print_events(related)


def cmd_check_markers(args):
    Repo()
    found = scan_markers()
    if not found:
        print("No conflict markers found in tracked files.")
        return 0
    for path, n, l in found:
        print(f"{path}:{n}: {l}")
    return EXIT_ATTENTION


def cmd_check_incorporated(args):
    repo = Repo()
    repo.fetch()
    target = args.target
    if re.fullmatch(r"C-\d+", target):
        target = find_change(load_events(repo), target)["commit"]
    ref = repo.canonical_ref if args.ref in ("main", "canonical", repo.canonical) else args.ref
    result = is_ancestor(target, ref)
    if result is None:
        print(f"{target}: commit not available locally")
        return 1
    print(f"{args.target} ({short(target)}) {'IS' if result else 'is NOT'} incorporated into {args.ref}")
    return 0 if result else EXIT_ATTENTION


# ---------------------------------------------------------------- INT

def cmd_int_start(args):
    repo = Repo()
    repo.fetch(all_refs=True)
    events = load_events(repo)
    ch = find_change(events, args.change_id)
    commit = ch["commit"]
    notes = verify_change_refs(repo, ch)
    if repo.merge_in_progress():
        raise GroupError("A merge is already in progress. Finish or abort it first.")
    dirty = repo.dirty_files()
    if dirty:
        raise GroupError("Uncommitted local work - protect it first (commit or stash), then INT again:\n  " +
                         "\n  ".join(dirty))
    branch = repo.branch()
    if branch == "(detached)":
        raise GroupError("You are on a detached HEAD. Switch to the branch you want to integrate into.")
    if branch == repo.canonical and not absorb_record_only_commits(repo, repo.canonical_ref):
        raise GroupError(f"Your local {branch} is behind {repo.remote}/{branch} in code. "
                         f"Run `git merge --ff-only {repo.remote}/{branch}` (or SYNC) first.")

    print(f"Integrating {ch['change_id']} by {ch['person_id']} into {branch}")
    print(f"  summary: {ch['summary']}")
    for ic in ch.get("interface_changes", []):
        print(f"  interface change: {ic}")
    for ki in ch.get("known_issues", []):
        print(f"  known issue: {ki}")
    for n in notes:
        print(f"  note: {n}")
    base = git("merge-base", "HEAD", commit)
    print(f"Incoming diff ({short(base)}..{short(commit)}):")
    print(git("diff", "--stat", base, commit) or "  (no file changes)")

    pending = {"change_id": ch["change_id"], "commit": commit, "target_branch": branch,
               "before_head": repo.head(), "conflicts": []}
    if is_ancestor(commit, "HEAD"):
        repo.state["pending_int"] = pending
        repo.save_state()
        print(f"\n{short(commit)} is already incorporated into {branch}. Verify and record with `groupctl int record`.")
        return 0
    p = git_raw("merge", "--no-ff", "--no-edit", "-m",
                f"Integrate {ch['change_id']} from {ch['branch']} ({short(commit)})", commit, check=False)
    pending["conflicts"] = conflicted_files()
    repo.state["pending_int"] = pending
    repo.save_state()
    if p.returncode != 0:
        if not pending["conflicts"]:
            raise GroupError(p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace"))
        print(f"\nGIT CONFLICT in: {', '.join(pending['conflicts'])}")
        print("For each file: inspect both sides (`git diff`, `git log --merge -p <file>`), understand both intents,")
        print("and resolve only if the intended combined behavior is clear. Then `git add` + `git commit`.")
        print("If it is not clear: `git merge --abort`, then `groupctl blocker ...` and ask the human.")
        return EXIT_ATTENTION
    print(f"\nLevel 1 OK: Git merged {ch['change_id']} cleanly (merge commit {short(repo.head())}).")
    print("A clean merge is NOT enough. Next: `groupctl check markers`, build, run tests, semantic review,")
    print(f"then `groupctl int record {ch['change_id']} --result ... --build ... --tests ... --semantic ... --summary ...`.")
    return 0


def absorb_record_only_commits(repo: Repo, remote_ref: str) -> bool:
    """Merge remote commits that only add .group/ records (e.g. teammates' events).

    Returns False when the remote also changed code, which needs SYNC and re-verification.
    """
    if not git_ok("rev-parse", "--verify", "-q", remote_ref) or is_ancestor(remote_ref, "HEAD"):
        return True
    base = git("merge-base", "HEAD", remote_ref)
    if not same_code(base, remote_ref):
        return False
    if git_ok("merge-base", "--is-ancestor", "HEAD", remote_ref):
        git("merge", "--ff-only", remote_ref)
    else:
        git("merge", "--no-edit", "-m", "Merge group records from canonical", remote_ref)
    return True


def push_verified_branch(repo: Repo, branch: str):
    remote_ref = f"refs/remotes/{repo.remote}/{branch}"
    for _ in range(5):
        repo.fetch()
        if not absorb_record_only_commits(repo, remote_ref):
            raise GroupError(f"{repo.remote}/{branch} gained code changes since you integrated. "
                             "SYNC, re-verify (tests + semantic review), then record again.")
        push = git_raw("push", repo.remote, f"HEAD:refs/heads/{branch}", check=False)
        if push.returncode == 0:
            return
        err = push.stderr.decode("utf-8", "replace")
        if "rejected" not in err and "fetch first" not in err:
            raise GroupError(f"Could not push {branch} (groupctl never force-pushes):\n{err.strip()}")
    raise GroupError(f"Could not push {branch} after repeated races; try again.")


def find_merge_commit(before_head: str | None, incoming: str) -> str | None:
    """The commit after `before_head` that merged `incoming` (not later fix-up commits)."""
    if not before_head:
        return None
    for line in lines(git("rev-list", "--parents", f"{before_head}..HEAD")):
        commit, *parents = line.split()
        if incoming in parents:
            return commit
    return None


def cmd_int_record(args):
    repo = Repo()
    if repo.merge_in_progress():
        raise GroupError("The merge is not finished: `git add` resolved files and `git commit`, or `git merge --abort`.")
    repo.fetch()
    events = load_events(repo)
    ch = find_change(events, args.change_id)
    pending = repo.state.get("pending_int") or {}
    if pending.get("change_id") != args.change_id:
        pending = {}
    branch, head = repo.branch(), repo.head()
    incorporated = bool(is_ancestor(ch["commit"], "HEAD"))
    verification = {"build": args.build, "tests": args.tests, "semantic_review": args.semantic}
    conflicts = args.conflict or pending.get("conflicts", [])

    if args.result == "success":
        if not incorporated:
            raise GroupError(f"{args.change_id} ({short(ch['commit'])}) is not incorporated into {branch}; cannot record success.")
        markers = scan_markers()
        if markers:
            raise GroupError("Leftover conflict markers:\n  " + "\n  ".join(f"{p}:{n}" for p, n, _ in markers))
        if "fail" in verification.values():
            raise GroupError("Verification has a failure; record --result failed or needs_human instead.")
        if args.tests == "not_run" or args.semantic == "not_run":
            raise GroupError("Success requires tests and semantic review to have been performed (not 'not_run').")
        if conflicts and not args.conflict_summary:
            raise GroupError(f"Conflicts occurred in {conflicts}; describe the resolution with --conflict-summary.")
        if repo.dirty_files():
            raise GroupError("Uncommitted changes remain; commit the integration (including fixes) first.")
        # Synthesis M1: --tests pass is a claim; require measured evidence for this exact commit.
        configured = repo.group.get("test_commands", [])
        if args.tests == "not_applicable" and configured:
            raise GroupError(f"--tests not_applicable, but the group configures test commands {configured}. "
                             "Run `groupctl test run` on the integrated commit.")
        if args.tests == "pass":
            problem = test_evidence_problem(repo, head)
            if problem:
                raise GroupError(f"--tests pass is not backed by evidence: {problem}.\n"
                                 "Run `groupctl test run` now (after any fix-up commits), then record again. "
                                 "Nothing was pushed.")
            verification["test_run"] = {k: repo.state["last_test"][k] for k in ("commit", "commands", "ran_at")}
        require_integrity(repo, "Recording INT success")
    elif args.tests == "pass" and test_evidence_problem(repo, head):
        warn("--tests pass without measured evidence for this commit; recorded as claimed only.")

    merge_commit =find_merge_commit(pending.get("before_head"), ch["commit"]) if incorporated and pending else None
    if args.result == "success":
        push_verified_branch(repo, branch)
        print(f"Pushed {branch} @ {short(repo.head())} so teammates can see the verified result.")
    else:
        # M1: an unverified or failed merge is never pushed (least of all to canonical); only the event is.
        print(f"NOT pushing {branch}: result is {args.result}. The merge stays local; "
              "teammates see the integration_result event. Fix and record again, or `git reset` "
              "the local merge after the group decides.")

    def make(evs):
        return new_event(repo, "integration_result", [ch["event_id"]] + list(args.related),
                         change_id=args.change_id, target_branch=branch, result=args.result,
                         merge_commit=merge_commit, conflicts=conflicts,
                         conflict_resolution_summary=args.conflict_summary or "",
                         verification=verification, summary=args.summary, verified_commit=head), {}
    publish_event(repo, make)
    repo.state.pop("pending_int", None)
    repo.save_state()


def cmd_int_status(args):
    repo = Repo()
    pending = repo.state.get("pending_int")
    if not pending:
        print("No integration in progress.")
        return
    print(json_text(pending), end="")
    print(f"merge in progress: {repo.merge_in_progress()}  unresolved: {conflicted_files() or 'none'}")
    print(f"commit incorporated into HEAD: {is_ancestor(pending['commit'], 'HEAD')}")


# ---------------------------------------------------------------- REV and simple events

def cmd_review(args):
    repo = Repo()
    repo.fetch(all_refs=True)
    events = load_events(repo)
    ch = find_change(events, args.change_id)
    verify_change_refs(repo, ch)
    tests_run = list(args.test)
    last = repo.state.get("last_test")
    if last and (last.get("change_id") == args.change_id or last.get("commit") == ch["commit"]):
        tests_run += [f"{c} [{last['scope']} @ {short(last['commit'])}: {last['automated_result']}, "
                      f"{last['passed']} passed, {last['failed']} failed]" for c in last["commands"]]
    if not tests_run:
        warn("no tests recorded for this review (--test). Teammates cannot see any test evidence.")

    def make(evs):
        fields = dict(change_id=args.change_id, verdict=args.verdict, summary=args.summary,
                      issues=args.issue, tests_run=tests_run, reviewed_commit=ch["commit"])
        if args.risk:
            fields["risks"] = args.risk
        if args.suggestion:
            fields["suggestions"] = args.suggestion
        return new_event(repo, "review", [ch["event_id"]] + list(args.related), **fields), {}
    publish_event(repo, make)
    print("A review is evidence only; nothing was merged.")


def cmd_finding(args):
    repo = Repo()
    publish_event(repo, lambda evs: (new_event(repo, "finding", args.related, summary=args.summary,
                                               evidence=args.evidence), {}))


def cmd_question(args):
    repo = Repo()

    def make(evs):
        return new_event(repo, "question", args.related, question_id=next_seq(evs, "question", "question_id", "Q"),
                         text=args.text, blocking=args.blocking), {}
    ev = publish_event(repo, make)
    print(f"Question id: {ev['question_id']}")


def cmd_answer(args):
    repo = Repo()
    repo.fetch()
    q = next((e for e in of_type(load_events(repo), "question") if e.get("question_id") == args.question_id), None)
    if not q:
        raise GroupError(f"No question {args.question_id}.")
    publish_event(repo, lambda evs: (new_event(repo, "answer", [q["event_id"]] + list(args.related),
                                               question_id=args.question_id, text=args.text), {}))


def cmd_blocker(args):
    repo = Repo()
    related = list(args.related)
    if args.change:
        repo.fetch()
        related.append(find_change(load_events(repo), args.change)["event_id"])

    def make(evs):
        fields = dict(summary=args.summary, requested_action=args.requested_action)
        if args.change:
            fields["blocking_change_id"] = args.change
        return new_event(repo, "blocker", related, **fields), {}
    publish_event(repo, make)


def cmd_resolve(args):
    repo = Repo()
    repo.fetch()
    if not any(b["event_id"] == args.blocker_event for b in of_type(load_events(repo), "blocker")):
        raise GroupError(f"No blocker event {args.blocker_event}.")
    publish_event(repo, lambda evs: (new_event(repo, "finding", [args.blocker_event], summary=args.summary,
                                               evidence=args.evidence, resolves=[args.blocker_event]), {}))


# ---------------------------------------------------------------- TEST

def parse_counts(output: str) -> dict | None:
    counts = {"passed": 0, "failed": 0, "skipped": 0}
    for line in reversed(output.splitlines()):  # pytest summary line
        found = re.findall(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed)\b", line)
        if found and (" in " in line or "==" in line):
            for n, word in found:
                key = {"error": "failed", "errors": "failed", "xfailed": "skipped", "xpassed": "passed"}.get(word, word)
                counts[key] += int(n)
            return counts
    m = re.search(r"^Ran (\d+) tests? in", output, re.M)  # unittest
    if m:
        total = int(m.group(1))
        tail = output[m.end():]
        failed = sum(int(n) for n in re.findall(r"(?:failures|errors|unexpected successes)=(\d+)", tail))
        skipped = sum(int(n) for n in re.findall(r"(?:skipped|expected failures)=(\d+)", tail))
        counts.update(failed=failed, skipped=skipped, passed=max(total - failed - skipped, 0))
        return counts
    return None


def resolve_scope(repo: Repo, scope: str | None):
    """Return (scope label, commit, use_worktree, change_id)."""
    if not scope or scope in ("current", "current_branch"):
        return "current_branch", repo.head(), False, None
    if scope in ("main", "canonical", repo.canonical):
        return "canonical_branch", repo.canonical_commit(), True, None
    if re.fullmatch(r"C-\d+", scope):
        ch = find_change(load_events(repo), scope)
        verify_change_refs(repo, ch)
        return f"change:{scope}", ch["commit"], True, scope
    raise GroupError(f"Unknown scope {scope!r}. Use current, main or a change id like C-17.")


def split_command(cmd: str) -> list[str]:
    """Split a check command into argv. Commands never run through a shell, so characters
    such as & | < > ; are plain arguments and cannot start other programs."""
    argv = shlex.split(cmd)
    if argv:
        argv[0] = shutil.which(argv[0]) or argv[0]  # resolves .exe/.cmd via PATHEXT on Windows
    return argv


def run_checks(commands: list[str], where: Path, timeout: int):
    results, outputs = [], []
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    for cmd in commands:
        print(f"$ {cmd}")
        try:
            p = subprocess.run(split_command(cmd), cwd=where, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=timeout)
            out, code = p.stdout.decode("utf-8", "replace"), p.returncode
        except ValueError as e:
            out, code = f"[cannot parse command: {e}]", 2
        except OSError as e:
            out, code = f"[cannot start command: {e}]", 127
        except subprocess.TimeoutExpired as e:
            out, code = (e.stdout or b"").decode("utf-8", "replace") + f"\n[timed out after {timeout}s]", 124
        tail = out.strip().splitlines()[-15:]
        print("\n".join(f"    {l}" for l in tail))
        print(f"    -> exit code {code}")
        results.append({"command": cmd, "exit_code": code, "counts": parse_counts(out)})
        outputs.append(f"$ {cmd}\n{out}\n[exit {code}]\n")
    return results, outputs


def cmd_test_run(args):
    repo = Repo()
    repo.fetch()
    label, commit, use_wt, change_id = resolve_scope(repo, args.scope)
    commands = args.cmd or repo.group.get("test_commands", [])
    uncommitted = label == "current_branch" and bool(repo.dirty_files())
    if uncommitted:
        warn("testing a working tree with uncommitted changes; the result cannot be tied exactly to a commit.")
    elif label == "current_branch":
        use_wt = True  # clean: test the exact commit in a disposable worktree, never the user's files
    print(f"TEST scope={label} commit={short(commit)}{' (isolated worktree)' if use_wt else ''}")

    ctx = checkout_at(commit) if use_wt else contextlib.nullcontext(repo.root)
    with ctx as where:
        markers = scan_markers(Path(where))
        print(f"Repository integrity: {'FAIL - conflict markers present' if markers else 'no conflict markers'}")
        results, outputs = run_checks(commands, Path(where), args.timeout)
        # a check that rewrites tracked files means its result does not describe this commit
        modified = lines(git("status", "--porcelain", "--untracked-files=no", cwd=where)) if use_wt else []
    if modified:
        print("FAIL - the checks modified tracked files: " + ", ".join(l[3:] for l in modified))
        outputs.append("[groupctl] checks modified tracked files:\n" + "\n".join(modified) + "\n")

    totals = {"passed": 0, "failed": 0, "skipped": 0}
    for r in results:
        for k, v in (r["counts"] or {}).items():
            totals[k] += v
    if not commands:
        automated = "not_available"
        print("No test commands configured (group.json test_commands or --cmd).")
    else:
        automated = "fail" if markers or modified or any(r["exit_code"] for r in results) else "pass"
    log_dir = repo.local / "test_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log = log_dir / f"{utc_now():%Y%m%dT%H%M%SZ}.log"
    log.write_text("".join(outputs), encoding="utf-8")
    repo.state["last_test"] = {
        "scope": label, "commit": commit, "change_id": change_id, "commands": commands,
        "automated_result": automated, **totals, "uncommitted_changes": uncommitted,
        "conflict_markers": len(markers), "command_results": [{"command": r["command"], "exit_code": r["exit_code"]}
                                                             for r in results],
        "log": str(log.relative_to(repo.root)), "ran_at": iso_z(utc_now()),
    }
    repo.save_state()
    print(f"\nAutomated result: {automated}  passed={totals['passed']} failed={totals['failed']} skipped={totals['skipped']}")
    print(f"Log: {log.relative_to(repo.root)}")
    if automated == "fail":
        print("Investigate before publishing: product bug, outdated test, or environment problem?")
        print("Never edit expected results just to make the test pass.")
    print("Publish with `groupctl test publish --summary ... [--human-check ...]`.")
    return 0 if automated in ("pass", "not_available") else EXIT_ATTENTION


def cmd_test_publish(args):
    repo = Repo()
    last = repo.state.get("last_test")
    if not last:
        raise GroupError("No local test run to publish. Run `groupctl test run` first.")
    result = args.result or last["automated_result"]
    if args.result and args.result != last["automated_result"]:
        warn(f"overriding measured result {last['automated_result']} with {args.result}; explain why in --summary.")
    if last["scope"] == "current_branch" and not git_ok("branch", "-r", "--contains", last["commit"]):
        warn("the tested commit is not on any remote branch yet; teammates cannot reproduce it until you push.")

    def make(evs):
        fields = dict(scope=last["scope"], commit=last["commit"], commands=last["commands"],
                      automated_result=result, passed=last["passed"], failed=last["failed"],
                      skipped=last["skipped"], human_checks_required=args.human_check, summary=args.summary,
                      command_results=last["command_results"])
        if last.get("change_id"):
            fields["change_id"] = last["change_id"]
        if last.get("uncommitted_changes"):
            fields["uncommitted_changes"] = True
        if args.environment_problem:
            fields["environment_problems"] = args.environment_problem
        return new_event(repo, "test_result", args.related, **fields), {}
    publish_event(repo, make)


# ---------------------------------------------------------------- FINAL

def section_bullets(md: str, heading: str) -> list[str]:
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    if not m:
        return []
    items = [l.strip()[2:].strip() for l in m.group(1).splitlines() if l.strip().startswith(("- ", "* "))]
    return [i for i in items if i.lower().strip(".()") not in ("none", "")]


def final_assessment(repo: Repo, events, canon: str) -> dict:
    changes = list_changes(events)
    reviews = of_type(events, "review")
    superseded = {c.get("supersedes_change_id"): c["change_id"] for c in changes if c.get("supersedes_change_id")}
    disposition = change_disposition(events)
    incorporated, outstanding, history_only = [], [], []
    for c in changes:
        if is_ancestor(c["commit"], canon):
            if c["change_id"] in disposition:  # F1: in history, but not accepted work
                history_only.append((c, disposition[c["change_id"]]))
            else:
                incorporated.append(c)
            continue
        verdicts = [r["verdict"] for r in reviews if r.get("change_id") == c["change_id"]]
        if c["change_id"] in superseded:
            why = f"superseded by {superseded[c['change_id']]}"
        elif verdicts and verdicts[-1] == "reject":
            why = "rejected in review"
        elif not c.get("proposed_for_integration", True):
            why = "not proposed for integration"
        else:
            why = "UNKNOWN - decide: integrate it, or record why it is excluded"
        outstanding.append((c, why))
    tests = []
    for t in of_type(events, "test_result"):
        if commit_exists(t.get("commit", "")) and same_code(t["commit"], canon):
            tests.append(t)
    return {"incorporated": incorporated, "outstanding": outstanding, "history_only": history_only, "tests": tests,
            "blockers": open_blockers(events), "questions": open_blocking_questions(events)}


def cmd_final_prepare(args):
    repo = Repo()
    me = repo.person_id
    repo.fetch(all_refs=True)
    events = load_events(repo)
    canon = repo.canonical_commit()
    a = final_assessment(repo, events, canon)
    members = load_members(repo)
    name = lambda p: f"{p} ({members[p]['display_name']})" if p in members else p

    issues = []
    latest = a["tests"][-1] if a["tests"] else None
    if not latest:
        issues.append("No test evidence for the canonical code. Run `groupctl test run --scope main` and publish it.")
    elif latest["automated_result"] != "pass":
        issues.append(f"Latest test result for canonical code is {latest['automated_result']} ({latest['event_id']}).")
    issues += [f"Outstanding change {c['change_id']} ({c['person_id']}): {why}" for c, why in a["outstanding"]
               if why.startswith("UNKNOWN")]
    issues += [f"Open blocker {b['event_id']}: {b['summary']}" for b in a["blockers"]]
    issues += [f"Unanswered blocking question {q['question_id']}: {q['text']}" for q in a["questions"]]
    issues += [f"Event integrity: {p}" for p in integrity_problems(repo)]
    previous = previous_final(repo, events)
    if previous:
        issues.append(f"This group has already finalized ({previous['final_result_event']}, canonical "
                      f"{short(previous['canonical_commit'])}, {previous['status']}). Publishing again replaces it "
                      "and requires `final publish --supersede-final`; the earlier FINAL stays in history.")

    assignment = repo.show(repo.group["assignment_file"]) or ""
    title = next((l.lstrip("# ").strip() for l in assignment.splitlines() if l.strip()), "(see assignment file)")
    ids = {c["change_id"] for c in a["incorporated"]}
    review_lines = [f"{r['change_id']}: {r['verdict']} by {name(r['person_id'])} - {r['summary']}"
                    for r in of_type(events, "review") if r.get("change_id") in ids]
    int_lines = [f"{i['change_id']} into {i['target_branch']}: {i['result']} by {name(i['person_id'])}"
                 f" (build={i['verification'].get('build')}, tests={i['verification'].get('tests')}, "
                 f"semantic={i['verification'].get('semantic_review')})"
                 for i in of_type(events, "integration_result") if i.get("change_id") in ids]
    test_lines = [f"{t['event_id']}: {t['automated_result']} - passed {t['passed']}, failed {t['failed']}, "
                  f"skipped {t['skipped']} on {short(t['commit'])} by {name(t['person_id'])}" for t in a["tests"]]
    human_checks = sorted({h for t in a["tests"] for h in t.get("human_checks_required", [])})
    known = [f"{c['change_id']}: {k}" for c in a["incorporated"] for k in c.get("known_issues", [])]
    concerns = [f"Change {c['change_id']} by {name(c['person_id'])} not in canonical: {why}" for c, why in a["outstanding"]]
    concerns += [f"Open blocker: {b['summary']} ({b['event_id']})" for b in a["blockers"]]
    concerns += [f"Unanswered blocking question {q['question_id']}: {q['text']}" for q in a["questions"]]

    roles: dict[str, list[str]] = {}
    for c in a["incorporated"]:
        roles.setdefault(c["person_id"], []).append(f"change {c['change_id']}")
    for e in of_type(events, "review", "integration_result", "test_result"):
        label = {"review": "review", "integration_result": "integration", "test_result": "testing"}[e["event_type"]]
        if label not in roles.setdefault(e["person_id"], []):
            roles[e["person_id"]].append(label)

    draft = f"""# Group Final Report (Candidate)

> Candidate prepared by {name(me)} at {iso_z(utc_now())}. Not final until a human confirms it.

## Assignment
{title} (`{repo.group['assignment_file']}`), group {repo.group['group_id']}.

## Result
TODO(agent): describe in a few sentences what the group produced, based on the canonical code.

## Canonical Commit
`{repo.canonical}` @ `{canon}`

## Important Changes
{bullets([f"{c['change_id']} by {name(c['person_id'])}: {c['summary']}" for c in a['incorporated']])}

In history only (superseded or rejected, not accepted work):
{bullets([f"{c['change_id']} by {name(c['person_id'])}: {why}" for c, why in a['history_only']])}

## Validation
Automated tests on the canonical code:
{bullets(test_lines, 'NO test evidence for this commit')}

Reviews:
{bullets(review_lines)}

Integrations:
{bullets(int_lines)}

Human checks still required:
{bullets(human_checks)}

## Known Limitations
{bullets(known)}

TODO(agent): add limitations found during final validation, or delete this line.

## Unresolved Concerns
{bullets(concerns)}

## Contributors
{bullets([f"{name(p)}: {', '.join(r)}" for p, r in sorted(roles.items())])}
"""
    path = repo.local / "final_candidate.md"
    path.write_text(draft, encoding="utf-8", newline="\n")
    repo.state["final"] = {"canonical_commit": canon, "prepared_by": me, "prepared_at": iso_z(utc_now())}
    repo.save_state()
    print(f"FINAL prepare: canonical {repo.canonical} @ {short(canon)}")
    print(f"  incorporated changes: {', '.join(sorted(ids)) or 'none'}")
    print(f"  outstanding changes:  {len(a['outstanding'])}")
    for c, why in a["outstanding"]:
        print(f"    {c['change_id']} by {c['person_id']}: {why}")
    print(f"  test evidence for canonical code: {len(a['tests'])} result(s)")
    print(f"\nDraft written to {path.relative_to(repo.root)} - the agent completes the TODO(agent) parts.")
    if issues:
        print("\nNOT READY to finalize silently:")
        for i in issues:
            print(f"  - {i}")
        print("Resolve these, or make sure the human explicitly accepts them as known limitations.")
        return EXIT_ATTENTION
    print("No unresolved issues detected mechanically. Next: `groupctl final candidate`.")
    return 0


def previous_final(repo: Repo, events) -> dict | None:
    """The FINAL currently on the canonical branch, if any (spec 05/07 do not limit FINAL to once;
    a repeat must explicitly supersede it, and the old records stay in Git history)."""
    raw = repo.show(f"{FINAL_DIR}/final.json")
    if not raw:
        return None
    try:
        final = json.loads(raw)
    except ValueError:
        raise GroupError(f"{FINAL_DIR}/final.json on {repo.canonical} is not valid JSON; run `groupctl validate`.")
    results = [e for e in of_type(events, "final_result") if e.get("canonical_commit") == final.get("canonical_commit")]
    return {"final_result_event": results[-1]["event_id"] if results else None,
            "canonical_commit": final.get("canonical_commit"), "status": final.get("status")}


def require_prepared(repo: Repo) -> str:
    prepared = repo.state.get("final")
    if not prepared:
        raise GroupError("Run `groupctl final prepare` first.")
    canon = repo.canonical_commit()
    if not same_code(prepared["canonical_commit"], canon):
        raise GroupError("Canonical code changed since `final prepare`. SYNC, re-test and prepare again.")
    return prepared["canonical_commit"]


def cmd_final_candidate(args):
    repo = Repo()
    repo.fetch()
    canon = require_prepared(repo)
    require_integrity(repo, "FINAL candidate")
    path = repo.local / "final_candidate.md"
    text = path.read_text(encoding="utf-8")
    if "TODO(agent)" in text:
        raise GroupError(f"{path.relative_to(repo.root)} still contains TODO(agent) placeholders.")
    events = load_events(repo)
    a = final_assessment(repo, events, canon)
    evidence = [t["event_id"] for t in a["tests"]] + [e["event_id"] for e in of_type(events, "review", "integration_result")
                                                      if e.get("change_id") in {c["change_id"] for c in a["incorporated"]}]

    def make(evs):
        ev = new_event(repo, "final_candidate", evidence, canonical_branch=repo.canonical, canonical_commit=canon,
                       candidate_report_path=f"{FINAL_DIR}/candidate.md",
                       test_evidence=[t["event_id"] for t in a["tests"]], evidence_considered=evidence,
                       known_issues=section_bullets(text, "Known Limitations"),
                       unresolved_concerns=section_bullets(text, "Unresolved Concerns"),
                       report_sha256=sha)
        return ev, {f"{FINAL_DIR}/candidate.md": text}
    sha = report_sha256(text)
    publish_event(repo, make)
    print(f"\nCandidate report SHA-256: {sha}")
    print("Show .group/final/candidate.md to the human now. Only after explicit confirmation of THIS report run:")
    print("  groupctl final publish --status completed|completed_with_known_limitations --yes "
          f"--confirm-report {sha[:12]}")
    print("If the report changes, publish a new candidate; the old confirmation no longer applies.")


def report_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def cmd_final_publish(args):
    repo = Repo()
    me = repo.person_id
    if not args.yes:
        raise GroupError("FINAL publish requires --yes, given only after the human confirmed the candidate report.")
    if not args.confirm_report or len(args.confirm_report) < 12:
        raise GroupError("FINAL publish requires --confirm-report <first 12+ hex of the candidate's SHA-256>, "
                         "so the confirmation names the exact report the human read (printed by `final candidate`).")
    repo.fetch()
    canon = require_prepared(repo)
    require_integrity(repo, "FINAL publish")
    events = load_events(repo)
    previous = previous_final(repo, events)
    if previous and not args.supersede_final:
        raise GroupError(f"This group has already finalized (canonical {short(previous['canonical_commit'])}, "
                         f"{previous['status']}). To replace that FINAL with this one, the group must decide so and "
                         "re-run with --supersede-final; the earlier FINAL stays in Git history and events.")
    if previous and previous["canonical_commit"] == canon:
        raise GroupError("The existing FINAL already covers this canonical commit; nothing to supersede.")
    candidates = [c for c in of_type(events, "final_candidate") if c.get("canonical_commit") == canon]
    if not candidates:
        raise GroupError("No published final_candidate for this canonical commit. Run `groupctl final candidate`.")
    text = repo.show(f"{FINAL_DIR}/candidate.md") or ""
    candidate = candidates[-1]
    confirmed = candidate.get("report_sha256")
    if not confirmed:
        raise GroupError("The latest final_candidate has no report_sha256 (older tool). Run `groupctl final candidate` again.")
    if not confirmed.startswith(args.confirm_report.lower()):
        raise GroupError(f"--confirm-report {args.confirm_report} does not match the latest candidate "
                         f"{candidate['event_id']} (SHA-256 {confirmed[:12]}...). Show the human that report and confirm it.")
    if report_sha256(text) != confirmed:
        raise GroupError(f"{FINAL_DIR}/candidate.md on {repo.canonical} does not match the confirmed report "
                         f"(SHA-256 {confirmed[:12]}...); it changed after the candidate was published. "
                         "Prepare and publish a new candidate, then ask the human again.")
    confirmation = {"candidate_event": candidate["event_id"], "report_sha256": confirmed, "confirmed_by": me,
                    "canonical_commit": canon}
    limitations = args.limitation or section_bullets(text, "Known Limitations")
    concerns = section_bullets(text, "Unresolved Concerns")
    a = final_assessment(repo, events, canon)
    passing = [t for t in a["tests"] if t["automated_result"] == "pass"]
    if args.status == "completed":
        if limitations or concerns:
            raise GroupError("The candidate lists known limitations or unresolved concerns; "
                             "use --status completed_with_known_limitations (honest reporting).")
        if not passing or a["tests"][-1]["automated_result"] != "pass":
            raise GroupError("No passing test evidence for the canonical code; "
                             "use --status completed_with_known_limitations or test again.")
        if a["blockers"]:
            raise GroupError("Open blockers exist; resolve them or use completed_with_known_limitations.")
    elif not (limitations or concerns):
        raise GroupError("completed_with_known_limitations needs at least one --limitation.")
    if not args.limitation:  # an explicit, human-confirmed list is used as given
        limitations = limitations + [c for c in concerns if c not in limitations]

    report = re.sub(r"^# Group Final Report \(Candidate\)\s*\n", "# Group Final Report\n", text, count=1)
    status_line = f"Status: **{args.status}**\n"
    if previous:
        status_line += (f"\nSupersedes the FINAL of canonical `{previous['canonical_commit']}` "
                        f"({previous['status']}, event {previous['final_result_event']}).\n")
    report = re.sub(r"^> Candidate prepared by .*\n", lambda m: status_line, report, count=1, flags=re.M)
    listed = section_bullets(text, "Known Limitations")
    added = [l for l in args.limitation if l not in listed]
    if added:  # keep the human-readable report consistent with final.json
        extra = "\nAdded when the group confirmed the final result:\n" + bullets(added) + "\n"
        m = re.search(r"^## Known Limitations\s*$.*?(?=^##\s|\Z)", report, re.M | re.S)
        report = report[:m.end()].rstrip("\n") + "\n" + extra + "\n" + report[m.end():] if m else report + extra
    now = iso_z(utc_now())
    final = {"protocol_version": PROTOCOL_VERSION, "group_id": repo.group["group_id"],
             "canonical_branch": repo.canonical, "canonical_commit": canon,
             "report_file": f"{FINAL_DIR}/final_report.md", "initiated_by": me, "created_at": now,
             "status": args.status, "known_limitations": limitations, "human_confirmation": confirmation}
    extra_fields, extra_related = {}, []
    if previous:
        final["supersedes"] = previous
        extra_fields["supersedes_final_event"] = previous["final_result_event"]
        extra_related = [previous["final_result_event"]] if previous["final_result_event"] else []

    def make(evs):
        ev = new_event(repo, "final_result", [candidate["event_id"]] + [t["event_id"] for t in a["tests"]] + extra_related,
                       **extra_fields,
                       canonical_branch=repo.canonical, canonical_commit=canon,
                       final_report_path=f"{FINAL_DIR}/final_report.md", test_evidence=[t["event_id"] for t in a["tests"]],
                       known_limitations=limitations, initiated_by=me, status=args.status,
                       human_confirmation=confirmation)
        return ev, {f"{FINAL_DIR}/final_report.md": report, f"{FINAL_DIR}/final.json": json_text(final)}
    publish_event(repo, make)
    print(f"\nFINAL complete: {repo.group['group_id']} result = {repo.canonical} @ {canon}")
    print(f"Report: {FINAL_DIR}/final_report.md   status: {args.status}")


# ---------------------------------------------------------------- VALIDATE

def cmd_validate(args):
    """Synthesis M4: aggregate diagnostics of the published .group/ records (all problems, not the first)."""
    repo = Repo()
    if not args.no_fetch:
        repo.fetch(all_refs=True)
    ref = repo.canonical_ref if args.ref in (None, "main", "canonical", repo.canonical) else args.ref
    problems = []
    raw = repo.show(".group/group.json", ref)
    group = {}
    if raw is None:
        problems.append(".group/group.json is missing")
    else:
        try:
            group = json.loads(raw)
        except ValueError as e:
            problems.append(f".group/group.json is not valid JSON: {e}")
    if group:
        problems += [f".group/group.json: missing field {f}" for f in
                     ("protocol_version", "group_id", "canonical_branch", "assignment_file") if f not in group]
        if group.get("protocol_version") not in (None, PROTOCOL_VERSION):
            problems.append(f".group/group.json: protocol_version {group['protocol_version']!r} is not {PROTOCOL_VERSION}")
        if group.get("assignment_file") and repo.show(group["assignment_file"], ref) is None:
            problems.append(f"assignment file {group['assignment_file']} is missing")
        tc = group.get("test_commands", [])
        if not isinstance(tc, list) or not all(isinstance(c, str) and c.strip() for c in tc):
            problems.append(".group/group.json: test_commands must be a list of non-empty strings")
    members = 0
    for path in lines(git("ls-tree", "-r", "--name-only", ref, "--", MEMBERS_DIR)):
        if not path.endswith(".json"):
            continue
        members += 1
        try:
            m = json.loads(repo.show(path, ref) or "")
        except ValueError:
            problems.append(f"{path}: not valid JSON")
            continue
        problems += [f"{path}: missing field {f}" for f in ("protocol_version", "person_id", "display_name", "joined_at")
                     if f not in m]
        if m.get("person_id") != Path(path).stem:
            problems.append(f"{path}: file name does not match person_id {m.get('person_id')!r}")
    if not members:
        problems.append("no member files in .group/members/")
    problems += integrity_problems(repo, ref)
    events = len([p for p in lines(git("ls-tree", "-r", "--name-only", ref, "--", EVENTS_DIR)) if p.endswith(".json")])
    print(f"VALIDATE {ref.split('/', 3)[-1]}: {members} member file(s), {events} event file(s)")
    if not problems:
        print("OK - .group/ records follow the repository and event contracts; no integrity problems.")
        return 0
    print(f"{len(problems)} problem(s):")
    for p in problems:
        print(f"  - {p}")
    return EXIT_ATTENTION


# ---------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="groupctl", description="Group collaboration helper (protocol 0.1).")
    sub = p.add_subparsers(dest="command", required=True)

    def add(name, func, help, aliases=()):
        sp = sub.add_parser(name, help=help, description=help, aliases=list(aliases))
        sp.set_defaults(func=func)
        return sp

    def related(sp):
        sp.add_argument("--related", action="append", default=[], metavar="EVENT_ID", help="related event id")

    sp = add("init", cmd_init, "Create the .group/ layout on the canonical branch (once per group).")
    sp.add_argument("--group-id", required=True)
    sp.add_argument("--canonical-branch", default="main")
    sp.add_argument("--assignment", help="markdown file to copy into .group/assignment/assignment.md")
    sp.add_argument("--test-command", action="append", default=[], help="default TEST command (repeatable)")
    sp.add_argument("--no-agent-files", action="store_true", help="do not install AGENTS.md/CLAUDE.md/GEMINI.md")
    sp.add_argument("--no-push", action="store_true")

    sp = add("join", cmd_join, "Set this clone's identity and publish the membership file if new.")
    sp.add_argument("person_id")
    sp.add_argument("--name", help="display name (required for new members)")
    sp.add_argument("--remote", help="remote name (default origin)")

    add("whoami", cmd_whoami, "Show this clone's identity.")
    sp = add("branch", cmd_branch, "Create/switch to your work branch people/<you>/<topic>.")
    sp.add_argument("topic")

    sp = add("status", cmd_status, "STATUS: where my work stands relative to the group.")
    sp.add_argument("--no-fetch", action="store_true")
    sp = add("sync", cmd_sync, "SYNC: fetch, read new events, merge canonical when safe.")
    sp.add_argument("--no-merge", action="store_true", help="only report, do not merge canonical")
    sp.add_argument("--peek", action="store_true", help="do not mark events as seen")

    sp = add("events", cmd_events, "List published events.")
    sp.add_argument("--new", action="store_true", help="only events not yet seen")
    sp.add_argument("--type", choices=EVENT_TYPES)
    sp.add_argument("--change")
    sp.add_argument("--person")
    sp.add_argument("--limit", type=int)
    sp.add_argument("--json", action="store_true")
    sp.add_argument("--no-fetch", action="store_true")
    sp = add("show", cmd_show, "Show one event as JSON (event id, change id or question id).")
    sp.add_argument("id")
    sp = add("validate", cmd_validate, "Check all published .group/ records and event integrity; list every problem.")
    sp.add_argument("--ref", help="ref to validate (default: canonical)")
    sp.add_argument("--no-fetch", action="store_true")

    sp = add("pub", cmd_pub, "PUB: push your branch and publish a change_published event.")
    sp.add_argument("--summary", required=True)
    sp.add_argument("--interface", action="append", default=[], help="interface/assumption change (repeatable)")
    sp.add_argument("--test", action="append", default=[], help="test command that was run (repeatable)")
    sp.add_argument("--known-issue", action="append", default=[])
    sp.add_argument("--not-for-integration", action="store_true")
    sp.add_argument("--supersedes", metavar="CHANGE_ID", help="this change replaces an earlier one")
    sp.add_argument("--allow-branch", action="store_true", help="publish from a non-personal branch")
    sp.add_argument("--allow-suspicious", action="store_true", help="human confirmed flagged content is intended")
    sp.add_argument("--allow-untested", metavar="REASON",
                    help="human-approved reason for publishing without passing test evidence (never for failing tests)")
    related(sp)

    change = add("change", lambda a: change.print_help(), "Inspect published changes.")
    csub = change.add_subparsers(dest="change_cmd")
    sp = csub.add_parser("list", help="List changes and where they are incorporated.")
    sp.set_defaults(func=cmd_change_list)
    sp = csub.add_parser("show", help="Verify a change's branch/commit and show its real diff.")
    sp.add_argument("change_id")
    sp.add_argument("--diff", action="store_true", help="print the full diff")
    sp.set_defaults(func=cmd_change_show)

    check = add("check", lambda a: check.print_help(), "Mechanical checks.")
    ksub = check.add_subparsers(dest="check_cmd")
    sp = ksub.add_parser("markers", help="Find leftover conflict markers.")
    sp.set_defaults(func=cmd_check_markers)
    sp = ksub.add_parser("incorporated", help="Is a commit / change incorporated into a ref?")
    sp.add_argument("target", help="commit or change id")
    sp.add_argument("--ref", default="HEAD", help="HEAD (default), main/canonical, or any ref")
    sp.set_defaults(func=cmd_check_incorporated)

    integ = add("int", lambda a: integ.print_help(), "INT: integrate a published change and record the result.")
    isub = integ.add_subparsers(dest="int_cmd")
    sp = isub.add_parser("start", help="Verify the change and merge its published commit.")
    sp.add_argument("change_id")
    sp.set_defaults(func=cmd_int_start)
    sp = isub.add_parser("status", help="Show the pending integration.")
    sp.set_defaults(func=cmd_int_status)
    sp = isub.add_parser("record", help="Verify incorporation and publish an integration_result.")
    sp.add_argument("change_id")
    sp.add_argument("--result", required=True, choices=INTEGRATION_RESULTS)
    sp.add_argument("--build", required=True, choices=CHECK_RESULTS)
    sp.add_argument("--tests", required=True, choices=CHECK_RESULTS)
    sp.add_argument("--semantic", required=True, choices=CHECK_RESULTS, help="semantic review outcome")
    sp.add_argument("--summary", required=True)
    sp.add_argument("--conflict-summary")
    sp.add_argument("--conflict", action="append", default=[], help="conflicted file (if not tracked by int start)")
    related(sp)
    sp.set_defaults(func=cmd_int_record)

    sp = add("review", cmd_review, "REV: publish a review of a change (never merges).", aliases=["rev"])
    sp.add_argument("change_id")
    sp.add_argument("--verdict", required=True, choices=VERDICTS)
    sp.add_argument("--summary", required=True)
    sp.add_argument("--issue", action="append", default=[], help="definite defect (repeatable)")
    sp.add_argument("--risk", action="append", default=[], help="plausible risk (repeatable)")
    sp.add_argument("--suggestion", action="append", default=[], help="subjective preference (repeatable)")
    sp.add_argument("--test", action="append", default=[], help="test command run during review")
    related(sp)

    test = add("test", lambda a: test.print_help(), "TEST: run checks and publish a test_result.")
    tsub = test.add_subparsers(dest="test_cmd")
    sp = tsub.add_parser("run", help="Run checks at a scope (current, main, or C-<n>).")
    sp.add_argument("--scope", default="current")
    sp.add_argument("--cmd", action="append", default=[],
                    help="command to run without a shell (default: group.json test_commands); "
                         "put pipes/redirection or long checks in a committed script")
    sp.add_argument("--timeout", type=int, default=1800)
    sp.set_defaults(func=cmd_test_run)
    sp = tsub.add_parser("publish", help="Publish the last local test run as a test_result event.")
    sp.add_argument("--summary", required=True)
    sp.add_argument("--human-check", action="append", default=[], help="concrete human check still required")
    sp.add_argument("--environment-problem", action="append", default=[])
    sp.add_argument("--result", choices=AUTOMATED_RESULTS, help="override measured result (explain in summary)")
    related(sp)
    sp.set_defaults(func=cmd_test_publish)

    sp = add("finding", cmd_finding, "Publish a finding.")
    sp.add_argument("--summary", required=True)
    sp.add_argument("--evidence", action="append", default=[])
    related(sp)
    sp = add("question", cmd_question, "Publish a question.")
    sp.add_argument("--text", required=True)
    sp.add_argument("--blocking", action="store_true")
    related(sp)
    sp = add("answer", cmd_answer, "Answer a question.")
    sp.add_argument("question_id")
    sp.add_argument("--text", required=True)
    related(sp)
    sp = add("blocker", cmd_blocker, "Publish a blocker.")
    sp.add_argument("--summary", required=True)
    sp.add_argument("--requested-action", required=True)
    sp.add_argument("--change", help="blocking change id")
    related(sp)
    sp = add("resolve", cmd_resolve, "Mark a blocker resolved (publishes a finding that resolves it).")
    sp.add_argument("blocker_event")
    sp.add_argument("--summary", required=True)
    sp.add_argument("--evidence", action="append", default=[])

    final = add("final", lambda a: final.print_help(), "FINAL: group finalization.")
    fsub = final.add_subparsers(dest="final_cmd")
    sp = fsub.add_parser("prepare", help="Assess group state and draft the candidate report locally.")
    sp.set_defaults(func=cmd_final_prepare)
    sp = fsub.add_parser("candidate", help="Publish candidate.md and a final_candidate event.")
    sp.set_defaults(func=cmd_final_candidate)
    sp = fsub.add_parser("publish", help="After human confirmation: final_report.md, final.json, final_result.")
    sp.add_argument("--status", required=True, choices=FINAL_STATUSES)
    sp.add_argument("--limitation", action="append", default=[])
    sp.add_argument("--yes", action="store_true", help="the human confirmed the candidate report")
    sp.add_argument("--confirm-report", metavar="SHA256_PREFIX",
                    help="first 12+ hex of the SHA-256 of the candidate report the human confirmed")
    sp.add_argument("--supersede-final", action="store_true",
                    help="the group decided to replace an existing FINAL (it stays in history)")
    sp.set_defaults(func=cmd_final_publish)
    return p


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        return args.func(args) or 0
    except GroupError as e:
        print(f"groupctl: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
