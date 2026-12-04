# Group Final Report (Candidate)

> Candidate prepared by P01 (Julie) at 2026-12-04T06:41:50Z. Not final until a human confirms it.

## Assignment
Pretty Activity Diagrams (`.group/assignment/assignment.md`), group I.

## Result
The canonical branch contains C-1's P02 modular browser renderer and its published browser-test evidence. It provides a static HTML/SVG activity-diagram renderer with parsing, activity nodes, control-flow structures, swimlanes, and browser checks. C-2 is not part of canonical main: its integrated final-app and expanded assignment/test material remain an outstanding change because its integration was recorded as needs_human.

## Canonical Commit
`main` @ `75299911572942095c13a57bfb685bd9c18e62cb`

## Important Changes
- C-1 by P02 (Sunny): Publish P02 V3.5 modular activity diagram renderer with repeatable browser tests for comparison.

In history only (superseded or rejected, not accepted work):
- (none)

## Validation
Automated tests on the canonical code:
- Group test harness: no configured group.json test commands; automated result unavailable.
- C-1's published browser evidence is author-reported and was not independently reproduced in this environment.

Reviews:
- (none)

Integrations:
- (none)

Human checks still required:
- Open the canonical renderer in Chrome and render the seven assignment categories.
- Confirm UML symbol shapes, labels, arrow endpoints, swimlanes, regions, and visual readability.
- Verify termination and continuation behavior against the assignment table.
- Confirm malformed input produces a visible diagnostic.

## Known Limitations
- C-1: Termination mapping is provisional: 0 is flow final, ◉ is activity final, C is continuation, and © is rejected pending teacher clarification.
- C-1: Browser automation checks DOM and behavior; full UML semantic conformance and visual readability remain to be reviewed.

Canonical main does not contain C-2's expanded renderer, comparison evidence, or updated assignment text. Automated canonical test evidence is unavailable because no test commands are configured.

## Unresolved Concerns
- Change C-2 by P03 (Potato) is not in canonical. It was integrated locally but recorded needs_human because of unresolved continuation/catch semantics and incomplete browser-test dependencies; the local merge was not pushed.

## Contributors
- P01 (Julie): review, integration
- P02 (Sunny): change C-1, review
- P03 (Potato): C-2 proposal and integrated renderer
