# Final Project Review and Response — Assignment 1: Static Activity Diagram

**Responsible Groups: G, H and I**

## 1. Executive Summary

The **Substantial** assessment is defensible. The review combined static sequence, state machine and activity diagrams in one row. It said complete coverage “was not established.” Our tests establish more than that row documents. In the probable noon build, both supplied notes appear beside their owners, accept and send actions use different outlines, the interrupt and exception examples have distinct paths, and all six ordinary pins in two object-flow examples meet their intended connections.

One readability issue was reproducible in that build. Five partition headings across two examples ended in ellipses. The later Stage2 export shows the missing dimensions, but two pairs of alternative guards now occupy the same space. **The later guard collisions must not be attributed to the noon build.** No evidence supports a blanket claim that any of the four feature families was absent. The unknown instructor archive and input set prevent a claim of exhaustive coverage.

The earlier isolated trial demonstrated a correction for the two overlapping guard pairs. The modified renderer passed 711 Activity tests and changed only the two affected SVGs in the 30 valid examples. GitHub denied write access to Stage2, so its published guard labels remain unchanged. The latest integrated version already improves partition headings. Our response is **choice iii**, reflecting partial improvement on GitHub.

## 2. Project Scope and Original Requirements

The baseline is the [repository transcription](https://github.com/julie0128ni/pretty-activity-diagrams/blob/d8185453f7f5f11de0bda22642e6ee57078142d8/assignment.md) of the instructor's summary and specification, sections A and B, lines 7–269. Section B.3 lists required symbols and additional details, B.4 maps operators, B.5 sets visual quality, B.7 separates interaction definitions and structural metadata, and B.8 provides seven evaluation categories. Appendix 1 supplies grammar context. Appendix 2 explicitly identifies T1–T15 as group development cases. These are traceable examples, with no claim that they constitute the instructor's entire test corpus.

The review concerns only the static AD rendering surface. B.6 excludes complete SD/SMD grammar, execution, optimal layout, editing and cross-diagram checking. Later assignment requirements for generators, editing, persistence and advanced profile features are excluded. B.5 still requires readable labels even when optimal routing is optional.

<!-- page break -->

## 3. Review Methodology and Repository Versions

The source review is the local **UML-Software-Review.html**, dated 25 December, table “Assignments 1 and 2”, static row for A/B/C, D/E/F and G/H/I. Its SHA-256 is `4be9a60600fa92d33b082d5f2139233b8cc20ced815a865aeedd590783e4815f`. Its closing qualification limits evidence to the archive and acknowledges incomplete visual inspection. The instructor's follow-up supplies the noon cutoff and four response choices. The original ZIP and four summaries fed to the AI were unavailable.

| Evidence ID | Source and exact revision | Interpretation |
|---|---|---|
| H | [Stage2 6813f9f3bedee2b65034d8769270124ba0afefc4](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/tree/6813f9f3bedee2b65034d8769270124ba0afefc4) | Likely noon main, tested from its own archive |
| L | [Stage2 f7482794675e74b4a7e66f0075aa26c14a69910b](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/tree/f7482794675e74b4a7e66f0075aa26c14a69910b) | Later remote HEAD observed at investigation, 22:42 Taipei |
| P | [Group I d8185453f7f5f11de0bda22642e6ee57078142d8](https://github.com/julie0128ni/pretty-activity-diagrams/tree/d8185453f7f5f11de0bda22642e6ee57078142d8) | Standalone final-app, includes 9ff7f4e |

Assuming noon in Asia/Taipei, the cutoff is 04:00 UTC. Following first parents from L through the public GitHub commits API gives H at 10:20:44 UTC on Dec 24, followed by 3745f15 at 06:16:44 UTC on Dec 25. History and source hashes record SHA, UTC time and first parent. Commit times alone cannot establish the ZIP contents or push times. The HTML gives no SHA. The older local Stage2 checkout at 3c45ba5 had a modified lockfile and was left untouched.

Stage2 vendors PrettyAD under `public/activity-lib/pad/`. Its README records Group I base [570edd5](https://github.com/julie0128ni/pretty-activity-diagrams/commit/570edd58c4d3450d4eaf5af96d962dca2859cb72). Of eight checked modules, H matches six byte for byte, while its parser and layout differ. L matches only text.js. The integration has evolved independently. A personal push does not update Stage2.

### Evidence boundaries

We compared the same numbered process-algebra examples in three independent builds. We checked model semantics, exported SVG text, text bounding boxes, pin geometry and selected screenshots. Additional Git snapshots isolate provenance. A separate local trial tests guard placement. H and L denote versions throughout, independent of the group names.

**Integration repository**<br>
[https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2)

**Standalone repository**<br>
[https://github.com/julie0128ni/pretty-activity-diagrams](https://github.com/julie0128ni/pretty-activity-diagrams)

<!-- page break -->

### 3.1 Issue provenance and original responsibility

**Reading the matrix.** GHI means the standalone baseline 570edd5 and its current successor P. H denotes reconstructed Stage2 at the cutoff. L is both the later comparison and the latest main observed. “Pass” is scoped to the named cases. The first four rows assess demonstrated support. The last three isolate presentation issues.

| Issue | Original GHI Version | Historical Stage2 | Latest Stage2 | Related Commit | Classification | Required Action |
|---|---|---|---|---|---|---|
| Annotations | Both notes and anchors | Both visible | Both visible | bce9302 | ALREADY IMPLEMENTED | Keep case 30. See guard rows |
| Messages | Accept, send, call | Pass 23–24 | Pass 23–24 | bce9302 | ALREADY IMPLEMENTED | No SD scope |
| Exceptional flows | T8, T10, two handlers | Pass 25–27 | Pass 25–27 | bce9302, 7eb44e1 | ALREADY IMPLEMENTED | Retain catch tests |
| Pins | Six attached pins | Six matched | Six matched | bce9302 | ALREADY IMPLEMENTED | Keep 19–20 |
| Partition header truncation | None | Five labels | None in 17–18 | cfeda3d | RESOLVED DOWNSTREAM | No duplicate fix |
| Guard label overlap | None | None | 13 and 17 | cfeda3d, d49bc5f | INTEGRATION REGRESSION | Review local trial downstream |
| Partition header background | White | White | Tinted 12–18 | cfeda3d | SPECIFICATION DIFFERENCE | Review static style |
| Narrow CJK wrap | Split in base, fixed in P | Split | Split | 9ff7f4e | ORIGINAL DEFECT | Already fixed in P |
| Entire instructor corpus | Unknown | Unknown | Unknown | No manifest | UNVERIFIED | Obtain original ZIP |

**Responsibility.** B.3–5 and B.7 make static symbols, metadata and legibility GHI responsibilities. The historical bridge abbreviated text that the standalone renderer displayed. The later projection changed layout and color. A shared visual criterion does not establish where a defect originated. Neither commit names nor authorship alone establish group responsibility.

**Evidence strength.** We ran seven builds through the same 34-case probe. Each produced 30 SVGs, rejected four invalid inputs and passed the focused model and geometry checks. The missing instructor corpus limits universal claims. No new production change to GHI was warranted by the seven concerns.

<!-- page break -->

### 3.2 Git lineage and controlled replay

**Original renderer.** [bce9302](https://github.com/julie0128ni/pretty-activity-diagrams/commit/bce9302ddc6ff2fe91bb5570c0e4b87c9e8c7729) introduced final-app with drawNote, drawPins, send registration and builder.catches. The first presence of code is distinct from proof of correct rendering. We replayed [570edd5](https://github.com/julie0128ni/pretty-activity-diagrams/commit/570edd58c4d3450d4eaf5af96d962dca2859cb72), the standalone source cited by Stage2. All 30 valid outputs matched P byte for byte.

**Earlier original defect, already closed.** With both protected body and handler ending in 0, bce9302 incorrectly retained the successor i2. [7eb44e1](https://github.com/julie0128ni/pretty-activity-diagrams/commit/7eb44e1b24cb8b8a2118ccc88cd87846b0ed6a2a) changed final-app/src/builder.js catches to account for handler completion. Direct Node replay of `([catch["E": i3 . 0]]: i1 . 0) >> i2 . C` rejected the unreachable successor in 7eb44e1, 570edd5 and P. Replacing the handler termination with C kept i2 reachable. See final-app/tests/run-tests.js 172–180. This predates the review.

**Integrated path.** [7f21b32](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/7f21b325f7d1ecb611e9630cf6f1d5f26f8f8e7d) already contains the Stage2 fitText call and vertical guard offset. H uml-bridge.js line 274 joins ancestor labels with a slash. The fixed header budget then shortens them. The exact earliest failing input is unknown.

| Replay point | Truncated labels | Overlapping pairs | Tinted header examples |
|---|---|---|---|
| GHI 570edd5 and P | 0 | 0 | 0 |
| Stage2 H and branch parent 3a55fa2 | 5 | 0 | 0 |
| Branch cfeda3d | 0 | 2 | 7 |
| Main merge d49bc5f and L | 0 | 2 | 7 |

**Branch versus main.** [3a55fa2](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/3a55fa280d6633f045d9ed4d8a9fd52d3d0b39ae) is the direct parent of [cfeda3d](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/cfeda3d0ebdbb741f4e264bb8c346e13a9f9d979). The latter existed on December 24 but reached main via [d49bc5f](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/d49bc5f3221632412c034a4a26297677a62a5da6), PR 35 at 14:31 Taipei on December 25. The first parent 8cc722c and H have identical public/activity-lib and src/activity trees. All 30 merge outputs match L. The branch result differs from L only in case 5.

**Mechanism in L.** public/activity-lib/uml-bridge.js fromProcessAlgebra 584–586 uses src/activity/semanticPartitions.ts importPartitions and freshPartitions (81, 128) for eligible models. Separate rows and columns restore phase names. public/activity-lib/model.js layoutPartitions 668–704 centers nodes per lane and resets routes. Shared downward exits expose the older label offset. pad/renderer.js renderSVG 272 assigns #e6f4f1 and #e9eff8. The change affected the tested integration path, without establishing individual fault.

<!-- page break -->

## 4. Evaluation of the AI-Generated Criticisms

> “Complete rendering of all supplied annotations, messages, exceptional flows and pins was not established.”

Verdicts address completeness of the applicable evidence. The word “all” cannot be tested against an unidentified corpus. An assertion that the illustrated functionality was wholly absent would be **MISTAKEN**, but the instructor made a narrower evidentiary statement.

| Concern | Requirement and implementation | Evidence and verdict |
|---|---|---|
| Annotations | B.3, B.5, B.7 notes, labels, guards, conditions, legible partitions. Notes and labels render. Some integrated labels lose information | H30, H5, H9, H17–18, L13 and L17. **PARTIALLY JUSTIFIED**. Keep full headings and separate coincident guards |
| Messages | B.3–4 accept events, send signals, calls and definitions. Separate accept, send, call and time symbols | H23–24 and matching L/P labels and node kinds. **INSUFFICIENT EVIDENCE for all supplied inputs**. Retain positive cases and request any additional AD fixtures |
| SD message arrows and lifelines | B.6 excludes full sequence grammar. Outside static AD | Invalid sequence syntax case 33. **NOT APPLICABLE**. Assess with A/B/C separately |
| Exceptional flows | B.3–4 interrupt, catch, raise and handler labels. Dashed regions, lightning edges and handler pins | H25–27, H29, T8 and T10, matching L/P examples. **INSUFFICIENT EVIDENCE for exhaustive coverage**. Add assertions for complex nested handlers before broad claims |
| Pins | B.3 and B.7 attached input/output rectangles and object flows. Typed labels, action-owned pins and object edges | Cases 19–20, six checked per build. **INSUFFICIENT EVIDENCE for all supplied inputs**. Preserve endpoint checks and compare any remaining supplied models |

### 4.1 Annotations

H30 shows a folded note on Validate Input and another on Save Record. The first comes from interaction metadata, the second from a context note. Both bodies survive wrapping, dashed anchors reach the intended actions and the boxes are clear of the arrows. H5 retains the retry guard and min/max bounds. H9 shows the ready join specification.

<figure><img src="review-evidence/6813f9f/30.png" alt="Figure 1"/><figcaption>Figure 1. H30. Both note bodies and their dashed action anchors remain visible.</figcaption></figure>

<!-- page break -->

### 4.2 Messages

B.3 names accept-event and send-signal actions. B.4 includes accept and process references. B.7 assigns meaningful names to interaction identifiers. There is no separate AD “message” primitive in that list. H23 shows the inward notch of Order Received, the call marker on Verify Order, the outward point of Notify Customer and an hourglass beside after 24 h. H24 / T9 connects Shift Ended to Print Daily Report and merges with the other path. These examples support the AD interpretation. They say nothing about sequence-message delivery or execution.

<figure><img src="review-evidence/6813f9f/23.png" alt="Figure 2"/><img src="review-evidence/6813f9f/24.png" alt="Figure 2"/><figcaption>Figure 2. H23 and H24. The receive notch and send point indicate different actions. Shift Ended joins the main flow after Print Daily Report.</figcaption></figure>

### 4.3 Exceptional Flows

H25 / T8 places Cancel Request inside a dashed rounded region. Its exit has a zigzag at the boundary and reaches Roll Back Changes. The normal path exits separately. H26 / T10 draws raise PaymentError inside a structured protected body, a labelled lightning connection and a handler pin on Refund Customer. H27 distinguishes DataError and Timeout, including a two-action handler. The documented convention continues from the protected body after handling. This is a drawing check, with no simulation claim. H29 provides an additional loop/interrupt rendering.

<figure><img src="review-evidence/6813f9f/25.png" alt="Figure 3"/><img src="review-evidence/6813f9f/27.png" alt="Figure 3"/><figcaption>Figure 3. H25 and H27. A cancellation leaves the interruptible region. Two handlers distinguish DataError from Timeout.</figcaption></figure>

<!-- page break -->

### Handler detail

<figure><img src="review-evidence/6813f9f/26.png" alt="Figure 4"/><figcaption>Figure 4. H26. PaymentError reaches the exception pin on Refund Customer. The ordinary exit is visually separate.</figcaption></figure>

### 4.4 Pins

H19 connects Write Report through the draft Report object to Review Report. H20 shows Take Order producing invoice and order. The respective consumers are Collect Payment and Ship Order. Each build passed the checks for six 10-by-10 rectangles, attachment to the action boundary, names and types, direction, edge endpoint and matching object name. H's drawing model can omit explicit pin IDs on edges, so the check uses the rendered rectangle and endpoint geometry. Exception pins are separate supporting evidence in H26–27. B.3 does not enumerate additional mandatory pin subtypes.

<figure><img src="review-evidence/6813f9f/19.png" alt="Figure 5"/><figcaption>Figure 5. H19. The draft Report connects Write Report to Review Report.</figcaption></figure>

<figure><img src="review-evidence/6813f9f/20.png" alt="Figure 6"/><figcaption>Figure 6. H20. Invoice and order follow separate object flows to their respective consumers.</figcaption></figure>

<!-- page break -->

## 5. Technical Investigation and Root Cause Analysis

### 5.1 Partition headings

H17 shortens three composite headers and H18 shortens two. The first two Customer headers in H17 cannot identify the phase from their visible text. H's `uml-bridge.js` lines 183 and 207–214 call fitText with lane width minus 44 and remove characters until an ellipsis fits. This affects readability, even though multidimensional layout as a separate advanced feature is outside this review. L17 and L18 separate role and phase. No ellipses remain in those fixtures. L also introduces tinted headers, a departure from B.5's strict black-on-white guidance.

<figure><img src="review-evidence/6813f9f/header.png" alt="Figure 7"/><img src="review-evidence/f748279/header.png" alt="Figure 7"/><figcaption>Figure 7. Example 17. Historical combined headers above and later Role and Phase headers below. The later export retains the phase names but uses colored bands.</figcaption></figure>

### 5.2 Guard placement

H13 separates approved and rejected. In L13 both edges start at (374,400) and go down. In L17 paid and unpaid start at (362,548) and go down. L's `pad/renderer.js` edgeLabels lines 64–79 offsets each downward guard by (+7,+13). The anchors coincide at (381,413) and (369,561) respectively. Both strings exist in the SVG, but the viewer cannot read both. A text-presence assertion alone would miss this defect.

### 5.3 Color and scope

The later TaskActivityDiagram--GHIP.docx provides no explicit partition fill rule. TaskCreatingAndModifyingHierarchicalActivityDiagrams_IP.docx calls for temporary highlight colors during membership editing and restoring ordinary colors afterward. Neither establishes permission for tinted static headers. We retain B.5 as the static baseline. Changing shared editor colors could remove useful interaction cues. A separate monochrome export treatment remains open.

<!-- page break -->

## 6. Solutions Considered

1. **Keep working symbols and add evidence.** This is the selected response for notes, events, exception examples and ordinary pins. Replacing the renderer would risk unrelated changes to shared measurements and routes.
2. **Separate branch exits or place guards on distinct segments.** Reproduce with structured examples 13 and 17 from L's pad/examples.js, export and inspect the two guards. Prefer different departure ports when possible. Otherwise choose non-overlapping anchors along the first distinct segments. Test both canvas and export, nearby nodes, short branches and loops. Routing changes can affect the shared editor and other teams' layouts. We tested the second approach locally.
3. **Preserve partition text and monochrome output.** Compare 17 and 18 across H and L. Retain L's separate dimension labels. Consider a white static export style and measured wrapping for future long headers. Avoid changing shared editor colors without agreement.
4. **Measure before extending.** Request the exact ZIP and any omitted fixtures. Add explicit guard-box and heading checks to the integrated suite after group review. Do not import the entire standalone source over independently changed modules.

## 7. Improvements Implemented

### 7.1 Local guard correction

In the L snapshot, public/activity-lib/pad/renderer.js, renderSVG near line 324, we adjusted only the guard text position. When a straight alternative shares the same departure point and vertical direction, the detour guard moves to the outside of its first separate vertical leg. The leg must span at least 30 units. The label is centered vertically with a seven-unit outward gap. Routes, node locations and process semantics stay unchanged.

The detour anchors are (452,488) for rejected and (293,636) for unpaid. The straight guards retain their original anchors. The patch targets the observed vertical–horizontal–vertical geometry. It does not address all possible branch configurations.

### 7.2 Prior changes and ownership

The existing personal commit 9ff7f4e, merged as d818545, changed text.js wrapText to scan long identifiers forward and tokenize supplementary characters intact. Tests at final-app/tests/run-tests.js 26–35 cover 10,001 W characters and a supplementary CJK character in a narrow label. B.5 directly requires fitting long names. Unicode edge handling supports that goal, with no separately stated Unicode requirement. Direct wrapText probes at width 8 and size 10 split U+20000 before A into surrogate halves in 570edd5, H and L. P preserves the character. This helper-level defect was not observed in the 30 supplied renders. Both Stage2 snapshots retain the original text.js. Changing that function alone would not separate identical guard anchors.

The change in header results between H and L was independently observed on GitHub snapshots. Authorship and motivation cannot be inferred from the visual difference. Group I made no Stage2 update in this investigation.

### 7.3 Remote verification

Remote HEAD checks returned L and P. A dry-run push to Stage2 returned HTTP 403, “Permission to ATOMIC-138/UML-Behavioral-Diagram-Stage2.git denied to julie0128ni.” No branch, commit, pull request or merge was published for the local trial. No branch for this trial is pending remotely. An authorized maintainer must review the patch and repeat the tests before integration.

<!-- page break -->

## 8. Testing and Verification Results

### 8.1 Controlled before-and-after comparison

Each pair shows the current GitHub export on the left and the isolated local trial on the right. The same structured input, browser and viewport were used. These are crops of the actual exported diagrams.

<figure><img src="review-evidence/baseline/crop13.png" alt="Figure 8"/><img src="review-evidence/trial/crop13.png" alt="Figure 8"/><figcaption>Figure 8. Example 13. Approved stays beneath the diamond. Rejected moves beside the route bypassing Approve Order.</figcaption></figure>

<figure><img src="review-evidence/baseline/crop17.png" alt="Figure 9"/><img src="review-evidence/trial/crop17.png" alt="Figure 9"/><figcaption>Figure 9. Example 17. Paid stays below the diamond. Unpaid moves left of the route bypassing Ship Parcel.</figcaption></figure>

| Measurement | Published L | Local trial |
|---|---:|---:|
| Activity regression tests | 711/711 | 711/711 |
| Valid SVG exports | 30/30 | 30/30 |
| Expected rejections | 4/4 | 4/4 |
| Examples with text collisions | 2 | 0 |
| Visible guard pairs in affected examples | 0/2 fully legible | 2/2 fully legible |

All 30 baseline SVGs matched the preserved L outputs byte for byte. Only 13.svg and 17.svg changed after the patch. Screenshots confirm that the relocated guards remain visible. This result is limited to the tested exports.

<!-- page break -->

### 8.2 Test inventory and reproducibility

| Run | Command | Observed outcome |
|---|---|---|
| H activity suite | npm.cmd test -- tests/activity | 4 files, 70/70 tests |
| L activity suite | npm.cmd test -- tests/activity | 49 files, 711/711 tests. Expanded suite, different scope |
| P regression | python tests/run_all.py | Node 128/128, Chrome 34/34 expected outcomes plus gallery, P01 pass, P02 87/87 |
| Independent Chrome probe | python review-evidence/probe.py SNAPSHOT_ROOT | 30 SVGs and 4 expected errors per version. H and P zero text-pair flags, L two |
| Focused checks | python -X utf8 review-evidence/check.py | All three completed. Visual flags reported separately |
| Image capture | python review-evidence/screens.py | Selected exported SVGs rasterized by Chrome |

**How to reproduce.** From the Group I root, install Python Playwright with local Chrome available. Extract the two linked Stage2 revisions separately into SNAPSHOT_ROOT/6813f9f and SNAPSHOT_ROOT/f748279, with package.json directly inside each. Run `npm.cmd ci --ignore-scripts --no-audit --no-fund` and the scoped npm command in each. Run the Python commands from the Group I root. The probe uses Vite on 127.0.0.1 port 5197. It loads the actual engine and calls structured PA import, document preparation, drawing conversion and SVG export. It renders the exported markup on a cleared page. This isolates static output from workspace CSS and editor controls. The PNGs show the exported SVG, not the entire live workspace.

**Call path.** Stage2 `src/activity/loadActivityEngine.ts` loadActivityEngine H91/L126 installs the shared parser. In `public/activity-lib/`, uml-bridge.js fromProcessAlgebra H394/L549 feeds model.js prepare H297/L602 and toDrawing H285/L406, then uml-bridge.js toPadModel H164/L280 and exportSVG H227/L367. H editor.js 419–420 uses that export path. H tests/activity/processAlgebra.test.js 9–16 checks node and edge counts and source preservation. Those assertions cannot establish legibility. P uses its own browser API. The existing Node suite checks interrupts and exceptions at 154–167, pin mapping at 182–190, and endpoint and node geometry at 234–241.

**Audit files.** H, L and P contain names, expressions, drawing models, text or errors. Adjacent numbered SVGs correspond to rows 1–30. The check matched the 14 textual Appendix 2 examples after whitespace normalization. T14 is a separate standalone gallery. The browser flags text bounding boxes intersecting by more than one pixel in both axes. Screenshots confirm both L flags. Absence of a flag cannot rule out clipping, text against a border, missing labels or inappropriate routing.

**Local replication.** Extract another L copy as trial and apply review-evidence/guard.patch there. Install the locked dependencies and run the same Activity suite. Run python review-evidence/compare.py SNAPSHOT_ROOT followed by python review-evidence/guards.py. The test package retains comparison.log and trial.log. The tables and figures here contain the material results.

**History replay.** Run review-evidence/trace.py against the same snapshot root with 3a55fa2, cfeda3d, d49bc5f and 570edd5 extracted under those names. Run lineage.py to compare SVGs and repeat focused checks. Run node review-evidence/catch.cjs and unicode.cjs separately with a standalone checkout path.

<!-- page break -->

## 9. Completed Requirements and Remaining Issues

All seven B.8 categories have concrete examples. The available evidence establishes pre-existing support for action notes, accept and send notation, interrupt and handler paths, typed object connections and basic control structures. The later build restores visible phase information in the tested headers. These results narrow the original evidence gap and identify two specific current failures despite green test suites.

Numbers below are **one-based example positions** in the audit files, distinct from T numbers. Paths for the source column are under `final-app/src/` in P. H shares the cited symbols, builder and renderer files. The integrated routes are listed in section 8. “Observed” applies to the examples only.

| Original requirement | Source and function | Evidence and disposition |
|---|---|---|
| B.1–2 browser, PA plus metadata to static drawing | api.js renderFromProcessAlgebra, parser.js parseProcessAlgebra, builder.js buildActivityDiagram, layout.js layoutDiagram | All three pipelines produced 30 valid drawings. Invalid cases 31–34 rejected. No parser change indicated |
| B.3–4 sequence, rounded centered actions, solid initial and control arrows | symbols.js register lines 152–157, 235–240, renderer.js renderSVG 114–164 | 1 T1, 19, 30 observed. P geometry tests check target outlines |
| Flow final X, activity final bullseye, continuation C | symbols.js 241–264, builder.js, tests/run-tests.js 76–90 under final-app | 2, 11, 28 T12 distinguish continuation and termination. No defect identified |
| Decision vs merge, alternative paths, guarded branches | symbols.js diamond registrations, renderer.js edgeLabels 49–61 | 3 T2, 4 T3, 6 and 10 T13 rendered. L13 and L17 fail guard readability |
| Parallel execution, fork and join bars, join condition | symbols.js 294–295, builder.js and renderer.js | 7 T4, 8 T5, 9 T6. Join condition visible. No failure observed |
| Loop return, guards and bounds | builder.js, layout.js layoutDiagram, renderer.js edgeLabels | 5 and 29 rendered. Additional deeply nested layouts remain unverified |
| Object name/type/state, buffers and stores | symbols.js objectSymbol 231–233 | 19–21, including draft and paid states. Inspect H21 |
| Typed input/output pins and object flows | builder.js parsePin 69 and objectFlows 678, symbols.js drawPins 100–111 | 19–20 passed focused geometry checks. No change indicated for these cases |

### Remaining scope

The numbered tests cover the original assignment categories. Later tests contribute regression evidence only. Counts across versions are not a measure of how many original requirements were fulfilled.

<!-- page break -->

### 9.1 Additional requirements and disposition

| Original requirement | Source and function | Evidence and disposition |
|---|---|---|
| Swimlanes, crossing flows and nested partitions | layout.js layoutDiagram, Stage2 toPadModel | 12 T7 and 13–18 rendered. H17–18 header loss, L13/17 guard collisions. Wider and nested inputs need review |
| CallBehaviorAction, accept event and send signal | symbols.js 164–207 | 22 T11, 23, 24 T9. Required shapes represented |
| Interruptible and structured regions, catches, raise and handlers | builder.js 539, catches 556–603, symbols.js 158, renderer.js 138–154 | 25 T8, 26 T10, 27 and 29. No confirmed defect in reviewed paths |
| Notes and annotation anchors | builder.js 702–705, symbols.js measureNote/drawNote 298–302, renderer.js 165 onward | 30 both notes readable. Test crowded multi-note placements before generalizing |
| B.5, B.10 typography, arrows, contrast, spacing, long labels | text.js wrapText, renderer.js renderSVG, geometry.js | P wrapping tests and geometry checks pass. L guard placement and tinted headers need attention. Text boxes do not test every line intersection |
| B.7 labels from definitions and independent placement data | examples/examples.js 40–67 under final-app, builder.js, renderer.js renderActivityDiagram | Typed object flows, actions and notes survive. P external model tests and gallery cover supplied coordinates |
| Extensibility and B.8–9 demonstration | symbols.js register 130, final-app/tests/run-tests.js 283–288 | P registration test and T14 gallery, 28 SVGs. All seven checklist categories exercised. B.9 is guidance |

### 9.2 Open items

L13 and L17 require a guard readability correction. L uses non-white header fills in those exports. The tested H truncation is historical for cases 17–18. Unseen inputs, arbitrary nesting, crowded annotations, full visual conformity and the exact grading archive remain unverified. The probe used structured layout and static export. No deployment, exhaustive UML certification or full cross-workspace regression is claimed.

The local guard trial resolves both measured collisions in isolation. The published L build still requires integration and a subsequent regression run. A monochrome static export should be reviewed separately. Neither change should silently alter the interactive styling used by other assignments.

## 10. Conclusion

The AI correctly identified a lack of complete verification. Treating the four features as missing would be mistaken. The supplied examples demonstrate notes, signals, handler notation and attached pins. The historical heading loss was real in the reconstructed build. The later GitHub version displays the missing dimensions, while guard readability and header styling remain open there.

**Response iii — partial resolution.** This choice describes the integrated repository. The heading improvement came from downstream development. No new GHI production edit was required or published in this review. The group does not claim that the local guard correction has reached GitHub or that the noon archive was modified.
