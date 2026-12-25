# Assignment 1 | Static Activity Diagrams
Group I individual investigation for discussion with Groups G and H • 25 December 2026

## 1. Executive Summary

The **Substantial** assessment is defensible. The review combined static sequence, state machine and activity diagrams in one row. It said complete coverage “was not established.” Our tests establish more than that row documents. In the probable noon build, both supplied notes appear beside their owners, accept and send actions use different outlines, the interrupt and exception examples have distinct paths, and all six ordinary pins in two object-flow examples meet their intended connections.

One readability issue was reproducible in that build. Five partition headings across two examples ended in ellipses. The later Stage2 export shows the missing dimensions, but two pairs of alternative guards now occupy the same space. **The later guard collisions must not be attributed to the noon build.** No evidence supports a blanket claim that any of the four feature families was absent. The unknown instructor archive and input set prevent a claim of exhaustive coverage.

This investigation produced a reproducible browser probe, model data, SVGs and screenshots. No application source was changed. The most useful next step is a narrowly targeted correction to shared branch routing or guard placement, subject to group approval.

## 2. Review Scope and Original Requirements

The baseline is the [repository transcription](assignment.md) of the instructor's summary and specification, sections A and B, lines 7–269. Section B.3 lists required symbols and additional details, B.4 maps operators, B.5 sets visual quality, B.7 separates interaction definitions and structural metadata, and B.8 provides seven evaluation categories. Appendix 1 supplies grammar context. Appendix 2 explicitly identifies T1–T15 as group development cases. These are traceable examples, with no claim that they constitute the instructor's entire test corpus.

The source review is the local **UML-Software-Review.html**, dated 25 December, table “Assignments 1 and 2”, static row for A/B/C, D/E/F and G/H/I. Its SHA-256 is `4be9a60600fa92d33b082d5f2139233b8cc20ced815a865aeedd590783e4815f`. Its closing qualification limits evidence to the archive and acknowledges incomplete visual inspection. The instructor's follow-up supplies the noon cutoff and four response choices. The original ZIP and four summaries fed to the AI were unavailable.

The review concerns only the static AD rendering surface. B.6 excludes complete SD/SMD grammar, execution, optimal layout, editing and cross-diagram checking. Later assignment requirements for generators, editing, persistence and advanced profile features are excluded. B.5 still requires readable labels even when optimal routing is optional.

## 3. Repository and Version Information

| Evidence ID | Source and exact revision | Interpretation |
|---|---|---|
| H | [Stage2 6813f9f3bedee2b65034d8769270124ba0afefc4](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/tree/6813f9f3bedee2b65034d8769270124ba0afefc4) | Likely noon main, tested from its own archive |
| L | [Stage2 f7482794675e74b4a7e66f0075aa26c14a69910b](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/tree/f7482794675e74b4a7e66f0075aa26c14a69910b) | Later remote HEAD observed at investigation, 22:42 Taipei |
| P | [Group I d8185453f7f5f11de0bda22642e6ee57078142d8](https://github.com/julie0128ni/pretty-activity-diagrams/tree/d8185453f7f5f11de0bda22642e6ee57078142d8) | Standalone final-app, includes 9ff7f4e |

Assuming noon in Asia/Taipei, the cutoff is 04:00 UTC. Following first parents from L through the public GitHub commits API gives H at 10:20:44 UTC on Dec 24, followed by 3745f15 at 06:16:44 UTC on Dec 25. [History and source hashes](review-evidence/history.txt) record SHA, UTC time and first parent. Commit times alone cannot establish the ZIP contents or push times. The HTML gives no SHA. The older local Stage2 checkout at 3c45ba5 had a modified lockfile and was left untouched.

Stage2 vendors PrettyAD under `public/activity-lib/pad/`. Its README records Group I base [570edd5](https://github.com/julie0128ni/pretty-activity-diagrams/commit/570edd58c4d3450d4eaf5af96d962dca2859cb72). Of eight checked modules, H matches six byte for byte, while its parser and layout differ. L matches only text.js. The integration has evolved independently. A personal push does not update Stage2.

## 4. Investigation of the AI Evaluation

Verdicts address completeness of the applicable evidence. The word “all” cannot be tested against an unidentified corpus. An assertion that the illustrated functionality was wholly absent would be **MISTAKEN**, but the instructor made a narrower evidentiary statement.

| AI Concern | Original Requirement | Existing Implementation | Test Evidence | Verdict | Recommended Action |
|---|---|---|---|---|---|
| Annotations | B.3, B.5, B.7 notes, labels, guards, conditions, legible partitions | Notes and labels render. Some integrated labels lose information | H30, H5, H9, H17–18, L13 and L17 | PARTIALLY JUSTIFIED | Keep full headings and separate coincident guards |
| Messages | B.3–4 accept events, send signals, calls and definitions | Separate accept, send, call and time symbols | H23–24 and matching L/P labels and node kinds | INSUFFICIENT EVIDENCE for all supplied inputs | Retain positive cases and request any additional AD fixtures |
| SD message arrows and lifelines | B.6 excludes full sequence grammar | Outside static AD | Invalid sequence syntax case 33 | NOT APPLICABLE | Assess with A/B/C separately |
| Exceptional flows | B.3–4 interrupt, catch, raise and handler labels | Dashed regions, lightning edges and handler pins | H25–27, H29, T8 and T10, matching L/P examples | INSUFFICIENT EVIDENCE for exhaustive coverage | Add assertions for complex nested handlers before broad claims |
| Pins | B.3 and B.7 attached input/output rectangles and object flows | Typed labels, action-owned pins and object edges | Cases 19–20, six checked per build | INSUFFICIENT EVIDENCE for all supplied inputs | Preserve endpoint checks and compare any remaining supplied models |

### 4.1 Annotations

[H30](review-evidence/6813f9f/30.png) shows a folded note on Validate Input and another on Save Record. The first comes from interaction metadata, the second from a context note. Both bodies survive wrapping, dashed anchors reach the intended actions and the boxes are clear of the arrows. [H5](review-evidence/6813f9f/5.svg) retains the retry guard and min/max bounds. [H9](review-evidence/6813f9f/9.svg) shows the ready join specification.

[H17](review-evidence/6813f9f/17.png) shortens three composite headers and [H18](review-evidence/6813f9f/18.png) shortens two. The first two Customer headers in H17 cannot identify the phase from their visible text. H's `uml-bridge.js` lines 183 and 207–214 call fitText with lane width minus 44 and remove characters until an ellipsis fits. This affects readability, even though multidimensional layout as a separate advanced feature is outside this review. [L17](review-evidence/f748279/17.png) and [L18](review-evidence/f748279/18.svg) separate role and phase. No ellipses remain in those fixtures. L also introduces tinted headers, a departure from B.5's strict black-on-white guidance.

[H13](review-evidence/6813f9f/13.png) separates approved and rejected. In [L13](review-evidence/f748279/13.png) both edges start at (374,400) and go down. In L17 paid and unpaid start at (362,548) and go down. L's `pad/renderer.js` edgeLabels lines 64–79 offsets each downward guard by (+7,+13). The anchors coincide at (381,413) and (369,561) respectively. Both strings exist in the SVG, but the viewer cannot read both. A text-presence assertion alone would miss this defect.

### 4.2 Messages

B.3 names accept-event and send-signal actions. B.4 includes accept and process references. B.7 assigns meaningful names to interaction identifiers. There is no separate AD “message” primitive in that list. [H23](review-evidence/6813f9f/23.png) shows the inward notch of Order Received, the call marker on Verify Order, the outward point of Notify Customer and an hourglass beside after 24 h. [H24 / T9](review-evidence/6813f9f/24.png) connects Shift Ended to Print Daily Report and merges with the other path. These examples support the AD interpretation. They say nothing about sequence-message delivery or execution.

### 4.3 Exceptional Flows

[H25 / T8](review-evidence/6813f9f/25.png) places Cancel Request inside a dashed rounded region. Its exit has a zigzag at the boundary and reaches Roll Back Changes. The normal path exits separately. [H26 / T10](review-evidence/6813f9f/26.png) draws raise PaymentError inside a structured protected body, a labelled lightning connection and a handler pin on Refund Customer. [H27](review-evidence/6813f9f/27.png) distinguishes DataError and Timeout, including a two-action handler. The documented convention continues from the protected body after handling. This is a drawing check, with no simulation claim. [H29](review-evidence/6813f9f/29.svg) provides an additional loop/interrupt rendering.

### 4.4 Pins

[H19](review-evidence/6813f9f/19.png) connects Write Report through the draft Report object to Review Report. [H20](review-evidence/6813f9f/20.png) shows Take Order producing invoice and order. The respective consumers are Collect Payment and Ship Order. Each build passed the checks for six 10-by-10 rectangles, attachment to the action boundary, names and types, direction, edge endpoint and matching object name. H's drawing model can omit explicit pin IDs on edges, so the check uses the rendered rectangle and endpoint geometry. Exception pins are separate supporting evidence in H26–27. B.3 does not enumerate additional mandatory pin subtypes.

## 5. Requirements Verification Results

Numbers below are **one-based example positions** in the audit files, distinct from T numbers. Paths for the source column are under `final-app/src/` in P. H shares the cited symbols, builder and renderer files. The integrated routes are listed in section 6. “Observed” applies to the examples only.

| Original requirement | Source and function | Evidence and disposition |
|---|---|---|
| B.1–2 browser, PA plus metadata to static drawing | api.js renderFromProcessAlgebra, parser.js parseProcessAlgebra, builder.js buildActivityDiagram, layout.js layoutDiagram | All three pipelines produced 30 valid drawings. Invalid cases 31–34 rejected. No parser change indicated |
| B.3–4 sequence, rounded centered actions, solid initial and control arrows | symbols.js register lines 152–157, 235–240, renderer.js renderSVG 114–164 | 1 T1, 19, 30 observed. P geometry tests check target outlines |
| Flow final X, activity final bullseye, continuation C | symbols.js 241–264, builder.js, tests/run-tests.js 76–90 under final-app | 2, 11, 28 T12 distinguish continuation and termination. No defect identified |
| Decision vs merge, alternative paths, guarded branches | symbols.js diamond registrations, renderer.js edgeLabels 49–61 | 3 T2, 4 T3, 6 and 10 T13 rendered. L13 and L17 fail guard readability |
| Parallel execution, fork and join bars, join condition | symbols.js 294–295, builder.js and renderer.js | 7 T4, 8 T5, 9 T6. Join condition visible. No failure observed |
| Loop return, guards and bounds | builder.js, layout.js layoutDiagram, renderer.js edgeLabels | 5 and 29 rendered. Additional deeply nested layouts remain unverified |
| Object name/type/state, buffers and stores | symbols.js objectSymbol 231–233 | 19–21, including draft and paid states. Inspect [H21](review-evidence/6813f9f/21.svg) |
| Typed input/output pins and object flows | builder.js parsePin 69 and objectFlows 678, symbols.js drawPins 100–111 | 19–20 passed focused geometry checks. No change indicated for these cases |
| Swimlanes, crossing flows and nested partitions | layout.js layoutDiagram, Stage2 toPadModel | 12 T7 and 13–18 rendered. H17–18 header loss, L13/17 guard collisions. Wider and nested inputs need review |
| CallBehaviorAction, accept event and send signal | symbols.js 164–207 | 22 T11, 23, 24 T9. Required shapes represented |
| Interruptible and structured regions, catches, raise and handlers | builder.js 539, catches 556–603, symbols.js 158, renderer.js 138–154 | 25 T8, 26 T10, 27 and 29. No confirmed defect in reviewed paths |
| Notes and annotation anchors | builder.js 702–705, symbols.js measureNote/drawNote 298–302, renderer.js 165 onward | 30 both notes readable. Test crowded multi-note placements before generalizing |
| B.5, B.10 typography, arrows, contrast, spacing, long labels | text.js wrapText, renderer.js renderSVG, geometry.js | P wrapping tests and geometry checks pass. L guard placement and tinted headers need attention. Text boxes do not test every line intersection |
| B.7 labels from definitions and independent placement data | examples/examples.js 40–67 under final-app, builder.js, renderer.js renderActivityDiagram | Typed object flows, actions and notes survive. P external model tests and gallery cover supplied coordinates |
| Extensibility and B.8–9 demonstration | symbols.js register 130, final-app/tests/run-tests.js 283–288 | P registration test and [T14 gallery](review-evidence/personal/gallery.png), 28 SVGs. All seven checklist categories exercised. B.9 is guidance |

## 6. Technical Evidence and Test Results

| Run | Command | Observed outcome |
|---|---|---|
| [H activity suite](review-evidence/6813f9f.log) | npm.cmd test -- tests/activity | 4 files, 70/70 tests |
| [L activity suite](review-evidence/f748279.log) | npm.cmd test -- tests/activity | 49 files, 711/711 tests. Expanded suite, different scope |
| [P regression](review-evidence/personal.log) | python tests/run_all.py | Node 128/128, Chrome 34/34 expected outcomes plus gallery, P01 pass, P02 87/87 |
| [Independent Chrome probe](review-evidence/probe.py) | python review-evidence/probe.py SNAPSHOT_ROOT | 30 SVGs and 4 expected errors per version. H and P zero text-pair flags, L two |
| [Focused checks](review-evidence/check.py) | python -X utf8 review-evidence/check.py | [All three completed](review-evidence/check.log). Visual flags reported separately |
| [Image capture](review-evidence/screens.py) | python review-evidence/screens.py | Selected exported SVGs rasterized by Chrome |

**How to reproduce.** From the Group I root, install Python Playwright with local Chrome available. Extract the two linked Stage2 revisions separately into SNAPSHOT_ROOT/6813f9f and SNAPSHOT_ROOT/f748279, with package.json directly inside each. Run `npm.cmd ci --ignore-scripts --no-audit --no-fund` and the scoped npm command in each. Run the Python commands from the Group I root. The probe uses Vite on 127.0.0.1 port 5197. It loads the actual engine and calls structured PA import, document preparation, drawing conversion and SVG export. It renders the exported markup on a cleared page. This isolates static output from workspace CSS and editor controls. The PNGs show the exported SVG, not the entire live workspace.

**Call path.** Stage2 `src/activity/loadActivityEngine.ts` loadActivityEngine H91/L126 installs the shared parser. In `public/activity-lib/`, uml-bridge.js fromProcessAlgebra H394/L549 feeds model.js prepare H297/L602 and toDrawing H285/L406, then uml-bridge.js toPadModel H164/L280 and exportSVG H227/L367. H editor.js 419–420 uses that export path. H tests/activity/processAlgebra.test.js 9–16 checks node and edge counts and source preservation. Those assertions cannot establish legibility. P uses its own browser API. The existing Node suite checks interrupts and exceptions at 154–167, pin mapping at 182–190, and endpoint and node geometry at 234–241.

**Audit files.** [H](review-evidence/6813f9f/audit.json), [L](review-evidence/f748279/audit.json) and [P](review-evidence/personal/audit.json) contain names, expressions, drawing models, text or errors. Adjacent numbered SVGs correspond to rows 1–30. The check matched the 14 textual Appendix 2 examples after whitespace normalization. T14 is a separate standalone gallery. The browser flags text bounding boxes intersecting by more than one pixel in both axes. Screenshots confirm both L flags. Absence of a flag cannot rule out clipping, text against a border, missing labels or inappropriate routing.

## 7. Solutions Considered

1. **Keep working symbols and add evidence.** This is the selected response for notes, events, exception examples and ordinary pins. Replacing the renderer would risk unrelated changes to shared measurements and routes.
2. **Separate branch exits or place guards on distinct segments.** Reproduce with structured examples 13 and 17 from L's pad/examples.js, export and inspect the two guards. Prefer different departure ports when possible. Otherwise choose non-overlapping anchors along the first distinct segments. Test both canvas and export, nearby nodes, short branches and loops. Routing changes can affect the shared editor and other teams' layouts. No patch was applied.
3. **Preserve partition text and monochrome output.** Compare 17 and 18 across H and L. Retain L's separate dimension labels. Consider a white static export style and measured wrapping for future long headers. Avoid changing shared editor colors without agreement.
4. **Measure before extending.** Request the exact ZIP and any omitted fixtures. Add explicit guard-box and heading checks to the integrated suite after group review. Do not import the entire standalone source over independently changed modules.

## 8. Improvements Implemented, If Applicable

This review added only evidence and isolated validation scripts. The existing personal commit 9ff7f4e, merged as d818545, changed text.js wrapText to scan long identifiers forward and tokenize supplementary characters intact. Tests at final-app/tests/run-tests.js 26–35 cover 10,001 W characters and a supplementary CJK character in a narrow label. B.5 directly requires fitting long names. Unicode edge handling supports that goal, with no separately stated Unicode requirement. Neither test demonstrates a fix for the four AI concerns. Both Stage2 snapshots retain the original text.js. Changing that function alone would not separate identical guard anchors.

The change in header results between H and L was independently observed on GitHub snapshots. Authorship and motivation cannot be inferred from the visual difference. Group I made no Stage2 update in this investigation.

## 9. Completed Requirements

All seven B.8 categories have concrete examples. The available evidence establishes pre-existing support for action notes, accept and send notation, interrupt and handler paths, typed object connections and basic control structures. The later build restores visible phase information in the tested headers. These results narrow the original evidence gap and identify two specific current failures despite green test suites.

## 10. Remaining Issues and Limitations

L13 and L17 require a guard readability correction. L uses non-white header fills in those exports. The tested H truncation is historical for cases 17–18. Unseen inputs, arbitrary nesting, crowded annotations, full visual conformity and the exact grading archive remain unverified. The probe used structured layout and static export. No deployment, exhaustive UML certification or full cross-workspace regression is claimed.

## 11. Conclusion and Proposed TXT Response

The AI was justified in reserving judgment on complete coverage. Dismissing the four capabilities as unimplemented would conflict with direct evidence. The reproducible problems concern label presentation. Group I recommends discussing **choice iii** if G/H/I confirm that the verified later Stage2 heading improvement qualifies as a shared update. Choice i overlooks the historical loss, ii overlooks current defects, and iv requires an explicit collective decision to accept a penalty. The earlier personal wrapping commit alone does not support iii. If the group cannot attribute a relevant update, defer selection until it agrees on action.

**Draft for discussion only**

> Choice iii. The updated Stage2 GitHub version displays the role and phase headings that were shortened in the earlier partition examples. Two issues remain in the tested static exports. The approved/rejected and paid/unpaid guards overlap in examples 13 and 17, and the partition headers use tinted fills instead of the requested white background. Complete coverage of the instructor's original input set remains unverified.

This is individual evidence for the joint report. The groups should reconcile their findings and agree on a single statement before submission.
