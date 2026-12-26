# Assignment 1 — Groups G, H and I
**Static Activity Diagrams · Final review · 26 December 2026**

## 1. Executive Summary

GHI built the browser renderer that turns Activity process algebra into labeled UML diagrams. We reproduced four rendering defects in the December 26 review snapshot. The class repository merged our corrections and a guard-placement refinement through [PR #43](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/pull/43). All four focused checks now pass on the merged revision. GHI also corrected the inherited loop defect in the original renderer. We select **ii** for the updated deliverables.

## 2. Original Assignment Requirements

The [original specification](https://github.com/julie0128ni/pretty-activity-diagrams/blob/3a5131e9bba28877cb1e12d948434bc9ef46d091/assignment.md) asks for a professional static rendering in the browser. Sections B.3–B.5 require recognizable action and control symbols, decisions and merges, forks and joins, object flows, partitions, annotations and readable labels on white. Process operators must preserve the intended connections. Interaction definitions and structural metadata supply information beyond the expression itself (B.7).

Section B.6 excludes optimal layout, execution and full cross-diagram editing. A label that hides a line still violates readability. We exercised editing and persistence because the integrated application shares rendering code.

## 3. December 25 and December 26 Review Comparison

| Instructor snapshot | Assessment of the shared static row |
|---|---|
| December 25 · [6813f9f](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/tree/6813f9f3bedee2b65034d8769270124ba0afefc4) | **Substantial.** The reviewer could not establish full coverage of annotations, messages, exceptional flows and pins. |
| December 26 · [f748279](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/tree/f7482794675e74b4a7e66f0075aa26c14a69910b) | **Substantial.** The reviewer recognizes expanded Activity semantics, identifies a State Machine placement issue and leaves some notation variants visually unchecked. |

The December 26 HTML identifies both archive revisions. We found no new criticism specific to Assignment 1 Activity rendering. The change in wording leaves coverage open. The instructor evaluated **f748279 before PR #43**. Weak sequencing and semantic regeneration belong to Assignment 4.

## 4. Evaluation of the AI Criticisms

The first review raises a valid evidence question. GHI already had note, pin, message and handler rendering in [the original implementation](https://github.com/julie0128ni/pretty-activity-diagrams/commit/bce9302ddc6ff2fe91bb5570c0e4b87c9e8c7729). We checked the following outputs again in both layouts.

- **Notes and messages.** Example 30 retains both note texts and their separate owners. Example 23 distinguishes accept, send, call and timed accept actions.
- **Exceptional flows.** Example 25 retains an interrupt. Examples 26–27 retain PaymentError, Timeout and DataError on exception paths.
- **Pins and partitions.** In 19–20 all six 10-unit pins meet the corresponding object edge at the boundary. Cases 12–18 include swimlanes, nested Shop membership, exclusions and the Role × Phase headings.

<!-- page -->

## 5. Confirmed Defects and Version History

The standalone [570edd5](https://github.com/julie0128ni/pretty-activity-diagrams/tree/570edd58c4d3450d4eaf5af96d962dca2859cb72) replay and the Stage2 snapshots separate inherited problems from later integration changes. An earlier unreachable-successor bug was already fixed in [7eb44e1](https://github.com/julie0128ni/pretty-activity-diagrams/commit/7eb44e1b24cb8b8a2118ccc88cd87846b0ed6a2a). When both a protected body and its handler terminate, the builder now rejects a following unreachable action.

| Issue | Standalone history | Stage2 history |
|---|---|---|
| P0 · Branch guards | No collision in 13 or 17 | Both pairs overlap by f748279. The earlier 6813f9f replay had neither collision. |
| P1 · Loop exits | Bounds in 5 and guard in 29 hide the exit line, through [3a5131e](https://github.com/julie0128ni/pretty-activity-diagrams/tree/3a5131e9bba28877cb1e12d948434bc9ef46d091). | Both snapshots inherit the problem in Structured layout. |
| P2 · Header fill | White in the standalone examples | Seven partition examples acquired interactive tints in static export. |
| P3 · Narrow labels | 570edd5 splits U+20000. [9ff7f4e](https://github.com/julie0128ni/pretty-activity-diagrams/commit/9ff7f4e28207fee55af7c5e105d9948d0e253867) fixes it, merged in [d818545](https://github.com/julie0128ni/pretty-activity-diagrams/commit/d8185453f7f5f11de0bda22642e6ee57078142d8). | Both snapshots retained the older wrapping helper. The narrow probe exposed the split. |

Earlier Stage2 work in [cfeda3d](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/cfeda3d0ebdbb741f4e264bb8c346e13a9f9d979), integrated through [PR #35](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/pull/35) at [d49bc5f](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/d49bc5f3221632412c034a4a26297677a62a5da6), restored five shortened headings in 17–18. The same replay boundary first shows P0 and P2. That heading repair predates our PR.

## 6. Technical Solutions Implemented

The [GHI repository](https://github.com/julie0128ni/pretty-activity-diagrams) holds the original renderer, report and evidence. The [personal Stage2 fork](https://github.com/julie0128ni/UML-Behavioral-Diagram-Stage2) hosted the contribution branch based on f748279. The [class repository](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2) is the integration target. The four GHI commits are in dependency order.

- [6d604c8](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/6d604c8fb25ce94a7593db171dbe0228a7478a18) relocates colliding guard text to clear positions along the route. Stored waypoints stay fixed.
- [cde1b65](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/cde1b65211539b8745eeef13629be1995f317c03) shares a clearance calculation between layout and automatic exit routing. It reserves the larger measured width of guard and constraint plus 16 units and respects existing points.
- [d2f6f39](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/d2f6f3935bdaade5c958342450977bbc769e606d) selects white headers for static export. The interactive diagram retains both partition colors.
- [2c363af](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/2c363afa530a837a86f92ce1d234027daed3ef5b) scans long words by Unicode code point and accumulates widths in one pass. A character wider than the line stays intact.

## 7. PR #43 and Final Integration

The [maintainer discussion](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/pull/43#issuecomment-8086619421) identified ambiguous shared segments and heading collisions. The added [90bc4ee](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/90bc4ee2ffd875d28663eef42357397a42debb3b) subtracts sibling overlaps before choosing midpoints and reserves region and partition headings. Four tests cover full and partial sharing and both heading types. Git records Codex as author.

**ben407481** merged [ce7d73b64ed8fd64f6f97cf74c0a0dcbad238ca6](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/ce7d73b64ed8fd64f6f97cf74c0a0dcbad238ca6) at 15:06:39 Taipei (07:06:39 UTC) on December 26. Its parents are [e9d15ce](https://github.com/ATOMIC-138/UML-Behavioral-Diagram-Stage2/commit/e9d15ced50c3e5debd718ece2494ffa58ac56e96) and 90bc4ee. All five commits remain in history. The 15 files differing from the PR tip concern IOD and hierarchy integration. All seven PR files match the tip exactly. Main matched the merge at verification.

<!-- page -->

## 8. Before-and-After Rendering Evidence

Chrome detail views from Structured SVG exports. Each pair uses the same framing. The left column shows the December 26 snapshot. The right column shows the merged build. Selected full SVGs and the audit scripts accompany this report.

| Before · f748279 | After · ce7d73b |
|---|---|
| ![13 before](review-evidence/post-merge/before13.png) | ![13 after](review-evidence/post-merge/after13.png) |
| ![17 before](review-evidence/post-merge/before17.png) | ![17 after](review-evidence/post-merge/after17.png) |
| ![5 before](review-evidence/post-merge/before5.png) | ![5 after](review-evidence/post-merge/after5.png) |
| ![29 before](review-evidence/post-merge/before29.png) | ![29 after](review-evidence/post-merge/after29.png) |
| ![Header before](review-evidence/post-merge/beforeheader.png) | ![Header after](review-evidence/post-merge/afterheader.png) |

**Rows 1–2 · Examples 13 and 17.** Approved/rejected and paid/unpaid now occupy separate branch positions. The second guard moves down in each view.

**Rows 3–4 · Examples 5 and 29.** The vertical exit clears the min/max constraint and the more-items guard. The old collision was visible in Structured. Smart also passed the clearance check.

**Row 5 · Example 17.** The static header changes to white. The canvas comparison retains both blue and green tints.

**Unicode evidence.** At width 8 and font size 10 the old helper split the surrogate pair. The merged result has U+20000 on line one and A on line two. A code-point assertion avoids dependence on installed glyphs.

<!-- page -->

## 9. Post-Merge Regression Testing

A fresh Stage2 clone at ce7d73b used Node 24.19.0, npm ci and installed Chrome on Windows. The tracked checkout remained clean. Each result below comes from a new run. The Activity suite is a subset of the full suite.

| Check | Phase 2 | Merged result |
|---|---|---|
| npm run typecheck / npm run build | Pass | Both passed |
| npm test | 1,945 | **1,965/1,965** across 165 files |
| npm test -- tests/activity | 719 | **725/725** across 50 files |
| Chrome SVG and JSON downloads | 60 | **60/60** across two layouts |
| Supplementary hierarchy and membership checks | 23 | **23/23** |

The 20 additional Vitest cases comprise 14 shared IOD algebra cases, two Activity hierarchy conversion cases and four Activity guard-placement cases. The latter six explain the Activity increase. Counts measure executed checks.

**Integrated behavior.** The cross-workspace run passed menu, State Machine, Sequence and Activity checks. Activity views exercised hierarchy navigation and reopening. The supplementary run covered nested frames, membership drafts, cancellation, acceptance, saving and Smart Open. Route editing, history, Undo/Redo and document isolation passed. The explicit waypoint tests also preserved stored coordinates.

**Rendering audit.** Each layout accepted 30 examples and rejected four invalid inputs. We matched 14 Appendix 2 expressions. Chrome measured text boxes, checked guard and constraint containment and sampled edge paths at one-unit intervals with a two-unit margin. Neither layout flagged an overlap, clipping of those labels or a sampled line hit. The export comparison normalized generated marker IDs. The 10,001-character test recovered every character.

**Reproduction.** The [evidence directory](https://github.com/julie0128ni/pretty-activity-diagrams/tree/main/review-evidence/post-merge) lists commands, version records, sample SVGs and the Chrome checks for both repositories.

## 10. Completed Requirements and Remaining Limitations

The tested diagrams preserve static symbols, connections, readable labels and partition structure. No new Assignment 1 failure was identified in the merged build. The instructor’s complete input set was unavailable. Sampling cannot certify every possible route, font, custom edit or notation combination. Unicode code-point preservation does not guarantee grapheme-cluster layout.

**Original GHI release.** [2cb0889](https://github.com/julie0128ni/pretty-activity-diagrams/commit/2cb088917f64be5b887c493ebff138e10b4e93a4) shares the loop width calculation between layout and routing. All 129 Node checks passed. Chrome rendered 30 valid cases and rejected four invalid inputs. Only SVGs 5 and 29 changed against the archived baseline. Both exit lines now clear the labels. The P01 and P02 suites passed. P0 and P2 did not reproduce here. P3 was already fixed.

## 11. Conclusion and Response Choice

**Choice ii.** Both repositories contain the applicable corrections. The verified builds passed regression testing. We found no remaining confirmed Assignment 1 defect within the reviewed scope.
