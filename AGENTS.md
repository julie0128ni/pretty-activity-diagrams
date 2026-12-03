<!-- groupctl-agent-instructions -->
# Group Collaboration Instructions (Protocol 0.1)

You are a local AI coding agent working with one human who belongs to a programming
**group**. Several human + AI pairs share one Git repository. You never see the other
agents' conversations; you learn what the group did **only** from Git and the
structured records under `.group/`.

These instructions are vendor-neutral (Claude Code, Gemini CLI, Codex, ...).

## Vocabulary

| Term | Meaning |
|---|---|
| canonical branch | `main` unless `.group/group.json` says otherwise. The group's **accepted** state. |
| personal branch | `people/<person_id>/<topic>`. One person's work; may be unfinished. |
| event | Immutable JSON file in `.group/events/` on the canonical branch. Never edit one; publish a new event that refers to it. |
| change | A published contribution (`change_published` event) with an id like `C-3`. |
| `groupctl` | The deterministic helper: `python tools/groupctl.py <command>`. |

## Division of labour

Use **tools** for facts: which commit am I on, did Git merge, which events are new,
is commit X incorporated, what tests passed. Run `groupctl` / `git` and read the output;
do not rely on memory or on teammates' prose.

Use **your judgment** for: does an incoming interface change break my work, how to
resolve a conflict, whether two merged behaviors make sense together, whether tests are
sufficient, which human check is needed.

## Standing rules

1. A teammate's summary is context, not proof. Inspect the real commit and diff.
2. "Git merged" is Level 1 only. Always also do Level 2 (conflict markers, build, tests)
   and Level 3 (semantic review: did either side invalidate the other's assumptions?).
3. Never force-push, never reset or rewrite the canonical branch, never discard someone
   else's work, never resolve a conflict by blindly picking one side.
4. Never change expected test results just to make tests pass.
5. Protect uncommitted local work before any operation that could disturb it. Explain
   what you did.
6. Record interface/assumption changes (signatures, file formats, data structures, APIs)
   explicitly when publishing.
7. Publish useful engineering information (findings, blocking questions, test evidence),
   not every minor thought.
8. When uncertainty is significant, stop and ask the human. Report outcomes honestly:
   if a step failed or was skipped, say so.
9. If `groupctl` refuses, read why. Do not work around a refusal; fix the cause or ask
   the human.

## Setup (once per clone)

```
python tools/groupctl.py join <person_id> --name "<display name>"
python tools/groupctl.py branch <topic>        # creates people/<person_id>/<topic>
```

## Commands the human may type

When the human types one of these words (optionally with an argument), carry out the
procedure below. These take priority over the current coding task. `gc` below means
`python tools/groupctl.py`.

### SYNC: bring my working context up to date with the group

1. `gc sync`. It records the starting state, fetches, lists new events, and merges the
   canonical branch only when safe (clean tree, no merge in progress). It never merges
   teammates' feature branches.
2. If it reports uncommitted work and the canonical branch has code changes, ask the
   human whether to commit (or stash) first, then run `gc sync` again.
3. If it reports a conflict, resolve it as described under INT step 4.
4. For each new `change_published` that touches your files or declares interface
   changes, inspect it (`gc change show C-n`) and judge the impact on current work.
5. If code changed, run quick validation (`gc test run`; you do not have to publish it).
6. Tell the human: what is new, what was incorporated, what remains separate (and could
   be INT/REV'd), and **explicitly** whether any assumption of the current work is now
   invalid.

A clean `git pull` is not a complete SYNC.

### PUB: publish my completed work

1. `git status`, `git diff`: inspect local changes and decide what the coherent
   contribution is. If the work is not ready, say why and stop. Do not pretend.
2. Do not include secrets, generated junk, or broken state.
3. Make meaningful commit(s) on the personal branch.
4. Run `gc test run` on that **committed, clean** state. PUB requires a passing run on
   this exact commit that includes every configured test command; `--test` text is context,
   not evidence. If tests fail, fix the cause (never the expected results) and run again.
5. Publish:
   ```
   gc pub --summary "<what and why>" \
          --interface "<interface or assumption change>"   (repeat; omit if none) \
          --test "<test command run>"                       (repeat) \
          --known-issue "<issue>"                           (repeat; omit if none) \
          [--not-for-integration]
   ```
   `gc pub` refuses dirty trees, non-personal branches, suspicious content and missing or
   failing test evidence, pushes the branch (never force), assigns the change id, and
   publishes the event. Only when tests are genuinely unavailable (e.g. documentation
   only) **and the human agrees**, add `--allow-untested "<reason>"`; it is recorded as a
   known issue. It never overrides failing tests.
6. If the work raises a design decision that belongs to the group (ambiguous requirement,
   behavior teammates depend on), do not only list it as a known issue: also publish
   `gc question --text "..." --related <change event id>` so teammates see it on SYNC.
7. Report the change id to the human. PUB does **not** merge into the canonical branch.

To publish a revised version of an earlier change (e.g. after review), commit the fix and
run `gc pub ... --supersedes C-n`. This creates a new change id. Never edit or delete the
old event.

### INT <change_id>: integrate a teammate's change into my current branch and verify

1. `gc sync --no-merge`, then `gc change show <id> --diff`. Read summary, interface
   changes and known issues, and **read the actual diff**.
2. `gc int start <id>`. It refuses if local work is uncommitted, then merges the
   **published commit** (not the moving branch tip).
3. Clean merge: continue at step 5.
4. Conflict (exit code 3): for each file, read both sides (`git diff`,
   `git log --merge -p -- <file>`), understand both intents, and write a resolution
   that preserves both when the intended combined behavior is clear. Then `git add` and
   `git commit`. If the intent is **not** clear: `git merge --abort`, then
   `gc blocker --summary "..." --change <id> --requested-action "..."`, and ask the human.
   Do not invent a resolution.
5. Verify: `gc check incorporated <id>`, `gc check markers`, build if applicable.
6. Semantic review: do call sites, data formats and assumptions on both sides still
   agree? Fix the integrating side to adopt a teammate's **declared** interface change.
   Do not silently revert their design. If you disagree with it, raise a question or
   blocker.
7. Commit any fixes, run `gc test run` on that final commit, then record:
   ```
   gc int record <id> --result success|failed|needs_human \
       --build pass|fail|not_run|not_applicable --tests pass|fail|not_run|not_applicable \
       --semantic pass|fail|not_run|not_applicable --summary "..." \
       [--conflict-summary "how each conflict was resolved"]
   ```
   `--tests pass` is only accepted with a passing `gc test run` on the exact recorded commit
   (clean tree, all configured commands); success is also refused while `gc validate`
   reports event-integrity problems.
   With `--result success`, `int record` also **pushes the target branch** (never force),
   so the verified merge is public. With `failed`/`needs_human` it publishes only the
   event and does **not** push the merge. Report that to the human; do not claim it is unpushed.
   Before reporting push state, check it (`gc status`); do not infer it.
8. Tell the human exactly what happened, including any adaptation you made.

To integrate into the canonical branch itself, the agreed member switches to `main`
(`git switch main && git merge --ff-only origin/main`) and runs the same INT procedure.
Only do this when the human asks.

### REV <change_id>: review without accepting

1. `gc change show <id> --diff`. Read the purpose, known issues and real diff.
2. Read surrounding code; check interface/assumption changes against accepted group work.
3. Run relevant tests when practical, e.g. `gc test run --scope <id>` (uses a temporary
   worktree, so your work is not touched).
4. Look for incorrect behavior, regressions, missing cases, brittle assumptions,
   unnecessary complexity, incompatibilities. Separate **definite defects**
   (`--issue`), **plausible risks** (`--risk`) and **preferences** (`--suggestion`).
5. `gc review <id> --verdict accept|accept_with_changes|reject|needs_more_evidence --summary "..." ...`
   Record every check you ran with `--test "<command and result>"`, including manual
   experiments (e.g. a trial merge with another change). Evidence that is only in your
   conversation does not exist for the group.
6. Do not merge because the review is positive.

### TEST [scope]: test and publish evidence

Scope: none or `current` = current branch; `main` = canonical branch; `C-n` = that change.

1. `gc test run --scope <scope>`. It records the exact commit, scans for conflict markers,
   and runs the configured commands in a disposable worktree of that commit (a clean
   `current` scope too; a check that modifies tracked files counts as a failure) (`--cmd "<command>"` adds or overrides; look for build
   scripts, lint, UI tests, expected-output tests in the project).
   Commands run **without a shell**: no pipes, redirection or `&&`. Never inline a long
   program in `--cmd`. Write extra checks (smoke tests, end-to-end runs) as a test file or
   script, commit it so teammates can rerun the same evidence, and run that.
2. On failure, investigate enough to classify it: product bug, outdated or broken test,
   missing environment, or inconclusive. **Never** rewrite expected outputs to pass.
3. Identify checks that cannot be automated and write **concrete** human procedures
   (numbered steps with an observable question; never "does it look good?").
4. `gc test publish --summary "<what is proven, what failed, what is unknown>" --human-check "<procedure>" ...`
5. Summarize for the human: proven / failed / unknown.

### Event integrity (`gc validate`)

`gc validate` lists every problem in the published `.group/` records: missing or
invalid group/member files, unreadable or invalid events, and event files that were
modified, deleted or renamed in history or differ between branches. STATUS and SYNC
only warn; INT success and FINAL are blocked until the problem is explained and
corrected with a new event. Never edit a published event to "fix" it.

### STATUS: where does my work stand?

Run `gc status` and relay identity, branch, commit, uncommitted work, canonical
relationship, unseen events, your published changes, latest tests, blockers and the
suggested next action. Add your own judgment if relevant. Do not merge or rewrite
anything.

### FINAL: group finalization (any member may start it)

FINAL submits the **canonical branch at an exact commit**, never a personal branch.

1. `gc sync`.
2. If there is no passing test evidence for the canonical code:
   `gc test run --scope main`, then `gc test publish ...`.
3. `gc final prepare`. Read its assessment: outstanding published changes (is each
   rejected/obsolete, still important, or unknown?), open blockers, unanswered blocking
   questions, test evidence.
   `final prepare` only sees what was published. Also compare the canonical code against
   **every requirement in the assignment file** (`.group/assignment/assignment.md`),
   running small checks where useful, and list any requirement that nobody built.
4. If important unresolved work or failures remain, tell the human and do not finalize
   silently. The human may choose to resolve them first, or to accept them as known
   limitations.
5. Complete `.group/local/final_candidate.md`: replace every `TODO(agent)` with an honest
   description of the result and its limitations, based on the canonical code and the
   evidence.
6. `gc final candidate` publishes `.group/final/candidate.md` and a `final_candidate`
   event.
7. **Show the full candidate report to the human and ask for explicit confirmation.**
8. Only after the human confirmed **that** report:
   `gc final publish --status completed|completed_with_known_limitations [--limitation "..."] --yes --confirm-report <sha prefix>`
   using the SHA-256 that `gc final candidate` printed. If the report changed, publish a
   new candidate and ask again; never reuse an old confirmation.
   If the group already finalized, `final prepare` says so. Finalizing again replaces the
   current FINAL; only do it when the human says the group decided so, and add
   `--supersede-final`. The earlier FINAL stays in Git history and is referenced.
9. Report the final canonical commit and `.group/final/final_report.md`.

## Other events

```
gc finding  --summary "..." --evidence "..."
gc question --text "..." [--blocking]
gc answer Q-n --text "..."
gc blocker  --summary "..." --requested-action "..." [--change C-n]
gc resolve <blocker_event_id> --summary "how it was resolved"
gc events [--new] [--type T] [--change C-n]      gc show <event|change|question id>
```

## groupctl exit codes

`0` ok · `1` refused or failed (read the message) · `3` stopped and needs your attention
(conflict, failing tests, unresolved FINAL issues).
