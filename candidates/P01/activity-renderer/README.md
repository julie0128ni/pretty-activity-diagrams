# UML Activity Diagram Renderer

Browser-only project, no npm dependencies. Open `standalone.html` directly, or serve the modular source with `python -m http.server 8000` and visit http://localhost:8000. Select an example, edit process algebra and JSON, then click Render diagram. Export SVG produces a vector image with a white background.

## Architecture
- parser.js: recursive descent parser, returns an AST for the AD subset.
- graph.js: AST → structured activity graph → simple rank-based coordinates.
- renderer.js: SVG symbol and edge rendering.
- examples.js: nine examples.
- app.js: browser controller.
- test.js: Node.js parser/graph smoke tests (`npm test`).

## Supported syntax / assumptions
Interaction prefixes `i1 . C`, `strict`, `>>`, `alt [guard1, guard2]`, `par`, `fork(...)`, `join[condition]`, `ref`, `raise`, `loop`, and AD attribute groups (`activityFinal`, `swimlanes`, `inlane`, `notinlane`, `interrupt`, `accept`, `catch`). Parenthesize mixed chain operators. Metadata supplies names, node types, pins, object nodes, object-flow endpoints, and optional positions keyed by generated node IDs. See examples.js. This is a visualization prototype, not a full ITG interpreter.

Assumptions to confirm with instructor: C and © continue; 0 and ◉ render as flow final unless activityFinal is applied; a top-level continuation leads to an activity final; par implies a fork and a join, while explicit fork leaves branches for an explicit join. The grammar alone does not determine every semantic detail. Weak sequencing, state-machine syntax, and SD-only fragments are rejected. `ref` is displayed as a call rather than expanded.

## Known limitations / integration TODO
- Basic rank layout, not optimized; edges and labels may overlap for complex graphs. Manual positions can override defaults.
- Interrupt/accept/catch are preliminary graphical mappings, not complete UML event/exception semantics. `raise` is drawn as a labeled action provisionally, not a send-signal action. Example 08 uses an independent accept-event action inside the interruptible region, with its outgoing interrupting edge leading outside.
- Lane groups, object partitions, nested/multiple partition membership and notinlane constraint resolution are not complete. Loop bounds are labels, not executable semantics.
- Example 07 supports explicit fromPin/toPin metadata for one vertically aligned output/input pin; arbitrary multi-pin routing, structured regions, and notes require further work. No full activity token semantics, validation or ITG generation.
- Tests cover parsing, graph generation and endpoint validity, not browser visual regression. All nine standalone examples were rendered in Chromium; examples 06–08 were visually inspected. Full UML semantic conformance remains unverified.

## V3
Decision and merge edges use separate left/right diamond vertices for the two-sided branch layout; guard labels are centered above their respective branch segments. Geometry regression tests added. Complex same-side branches and arbitrary layout still require more routing work.

## V5 — textbook notation, examples 01–09 only
The supplied textbook Tables 12.1–12.3 are the visual reference. Removed the extra reference-order example. Control and object flows use solid lines with open arrowheads; flow final has an X reaching the circle; actions use rounded corners; the data example uses only its object/pin path between the actions, without redundant control flow. Interrupting edges use a lightning-shaped segment at the boundary. Named pin anchors are supported for the downward layout. The nine examples do not cover every notation in the tables (e.g. time-event hourglass, expansion regions, parameter sets, local pre/postconditions); those are not claimed as implemented. Full semantic conformance and arbitrary routing remain outside this revision.

## V6 — ISO/IEC 19505-2:2012 / OMG UML 2.4.1
Normative reference: supplied formal/2012-05-07 PDF, Chapter 12, especially sections 12.3.5 (ActivityEdge, p.342), 12.3.10 (ActivityPartition, p.358), 12.3.14 (CallBehaviorAction, p.366), 12.3.22 (DecisionNode, p.378), 12.3.29–31 (FlowFinal/Fork/Initial, pp.394–397), 12.3.33–34 (InterruptibleActivityRegion/Join, pp.399–401), 12.3.36–38 (Merge/ObjectFlow/ObjectNode, pp.406–413), 12.3.44 (Pin, p.421), 12.3.46 (SendSignalAction, p.429), and 12.4 Tables 12.1–12.3 (pp.438–442). Page numbers are printed document pages.

Changes: shared partition boundary is a single line; guard labels are placed without a white mask; fork/join connections with aligned peers get distinct anchors; example 03 uses the default AND join rather than the undefined expression `all`. Example 05 uses an explicit counter initialization/increment and guarded decision to visualize bounds, removes the incorrect single-input exit merge, and exits directly on [else]. The loop counter expansion is a project-specific mapping (not defined by UML); assumes minimum iterations are required and the condition governs additional iterations. Fixed coordinates/route for example 05 are presentation metadata, not an optimized layout. Exception handler (`catch`) now reports unsupported rather than drawing an incorrect handler. Earlier references to provisional catch support and loop bounds as labels are superseded by this revision.

Verification: nine examples render in Chromium; screenshots were reviewed together; Node tests check graph endpoints, control-node degree, guards, example 05 loop bound representation, and prior regression cases. This is a static AD subset, not ISO conformance certification; exception handlers, time-event hourglass, expansion regions, parameter sets, local pre/postconditions, arbitrary pin routing, and full token semantics remain outside this revision. The mapping of the teacher's process algebra (especially terminal symbols and loop bounds) still requires instructor confirmation.

## V7 — Loop notation and layout
The loop keeps separate merge and decision nodes in its semantic graph but combines them into a single diamond in the presentation graph, as permitted by ISO/IEC 19505-2:2012 §12.3.36. Example 05 uses supplied coordinates and routes: the return edge leaves the bottom of the increment action, clears the node, then enters the left vertex. Guards and the original bounded-loop counter semantics are retained. Other examples remain unchanged. General optimal layout and full UML conformance remain outside scope.

## V8 — General structured layout and loop routing
- Branch ownership is recorded by the graph builder. Recursive width measurement allocates disjoint horizontal space to nested alternatives and parallel branches. Synchronization bars span only their own immediate peers. Forward rank calculation excludes loop returns.
- Unbounded and bounded loops now receive explicit, generated return and exit routes: the return leaves the body's completion node, passes through a left gutter, and enters the combined merge/decision; the exit uses a separate right gutter. Example 05 no longer has fixed coordinates or routes. A fixed count such as `loop(3,3)` uses `[count < 3]` with `[else]` as its complement, retaining initialization and increment actions. (This is a project-specific loop interpretation.)
- Editing a built-in source expression automatically ignores unchanged example-specific geometry and object-flow overrides from that example. Explicitly edited metadata remains supported. Examples 07 and 08 still use supplied geometry; lane diagrams use the previous basic rank layout. Arbitrary combined loops/swimlanes, multiple same-side diamond branches, and complex object/interrupt flows are not fully routed or certified.
- Regression tests include the three user-reported inputs and seven additional combinations. No extra entries are added to the nine-example selector. `npm test` checks graph structure, return path anchors, fixed-count guards, and bounding-box separation for these custom cases. It is not a proof of all UML semantics or all possible layouts.


## V9 防呆功能
輸入變更立即清除舊圖並停用匯出；重新繪圖時驗證語法、JSON、已支援節點種類、Pin 名稱及基本 UML 連線數量。缺少名稱使用 ID 並警告。Reset example 恢復選中的範例。Ctrl+Enter 重新繪圖。舊範例專屬排版資料會在語法變更後忽略並提示。修正 fork 進入合併迴圈菱形的上方錨點。驗證不是完整 UML 語意或幾何驗證。

## V11 — validation and routing
- The parser rejects an optional `alt` guard list unless it contains exactly two nonempty conditions and follows the first `alt`.
- Rendering is transactional: the previous SVG and export state are cleared before validation, and the new SVG is committed only on success. Errors are shown in a prominent diagnostic panel, with a correction example and a button to focus the relevant field.
- Forward entries to a combined merge/decision use its top port; loop returns use the left port. The reported fork + loop case was checked in actual Chromium rendering.
- `npm test` checks all nine examples, ten custom cases, and input/port regressions. Browser checks used the standalone HTML content in Chromium; the environment blocked local HTTP navigation, so Live Server integration was not independently browser-tested.
- Complex custom swimlane/loop layouts and general edge collision detection remain limitations; this is not full ISO UML conformance.

## V11 regression fixes
- An interruptible group owns separate body and handler layout scopes. Handler actions are ranked after the region members; the boundary includes explicit internal loop routes. The interrupt edge crosses the boundary and ends at the handler entry. Normal and handler continuations merge before the enclosing continuation (project semantic assumption).
- Sequential composition after a completely terminated flow is rejected as unreachable rather than creating disconnected nodes.
- `checkGeometry` rejects overlapping node bounding boxes, out-of-canvas nodes and explicit route points, and invalid computed interrupt-region membership. Errors use the existing prominent diagnostic panel and disable SVG export.
- Example 08 now uses generated layout rather than hardcoded coordinates. Only nine examples remain in the menu. Example 07 still uses supplied presentation metadata.
- Regression tests include interrupt + loop, mixed final nodes, unreachable continuation, and intentionally overlapping coordinates. These are not additional menu examples.
- Limitations: not a general obstacle-avoiding router or full UML validator. Edge/label intersections, arbitrary explicit layouts, nested/multiple interrupt regions, interrupt regions combined with swimlanes, and complete exception semantics are not fully verified. The exact algebra for the first reported screenshot was not provided; mixed-final and overlap tests cover the reported symptom, not an exact reproduction.

## V12 — Exception Handler / Raise Exception

V12 supersedes earlier statements that `catch` is unsupported. The example selector still contains only 01–09. Use custom source input and `{}` or an interaction-label JSON object to test:

```text
([catch["DataError": i2 . C]]: i1 . raise["DataError"]) >> i3 . C
([catch["DataError": i3 . C, "Timeout": i4 . i5 . C]]: i1 . i2 . C) >> i6 . C
([catch["Outer": i4 . C]]: ([catch["Inner": i2 . raise["Outer"]]]: i1 . raise["Inner"])) >> i5 . C
```

Notation basis: ISO/IEC 19505-2:2012 (UML 2.4.1), §11.3.30 (p.279), §12.3.23 (pp.379–382, Figs.12.79–12.81), §12.3.48 (pp.431–434). A protected structured node and its handler bodies are sibling `«structured»` nodes. The exception relationship uses a labeled lightning symbol ending at the handler's exception input square; it is not a control-flow edge. Normal continuation is drawn from the protected node (handler completion is implicit). `raise` is a labeled Action with a symbolic exception input, not SendSignalAction; there is no normal successor after it. The UML standard does not prescribe a separate shape for RaiseExceptionAction.

Implementation decisions / limits: exception names are symbolic, matching explicit raises by exact name; ordinary interaction calls may raise unspecified exceptions. No exception object creation, classifier inheritance, token simulation, or complete exception propagation semantics are implemented. The pin is a visual representation of an input; the algebra does not provide the actual instance/value specification. Nested protected/handler bodies use recursive graph rendering; synthetic internal initial/completion nodes are suppressed when possible, but a guarded completion marker is retained when needed. The top-level status count counts presentation groups as single nodes. Manual coordinates or swimlanes at the same layout level as catch are rejected. Same-group catch plus interrupt/accept/swimlanes/activityFinal is not supported; other complex combinations are not fully verified. Exception handlers with explicit final behavior or parallel branches may require additional semantics; this is a static renderer, not full ISO conformance.

Validation rejects missing quotes, empty/duplicate exception names and unreachable continuations. Possible explicit uncaught names produce a warning. `npm test` includes six positive cases, invalid input checks and propagation checks. Browser regression checks used Chromium with the standalone document content (local file navigation is blocked in this environment), nine original examples, four valid exception cases and four invalid cases. The Live Server route was not independently verified.

## V13 — Exception notation and entry refinement

- Keep internal initial nodes and entry edges in structured bodies; guard diamonds no longer appear without incoming flow.
- Crop nested structured bodies using the visible left/right extent rather than the symmetrical layout reservation.
- RaiseExceptionAction has no normal output edge. Its input is rendered as a ValuePin (UML 2.4.1 §12.3.50, p.435), with a value specification beside it. The default `exception("E")` is a symbolic expression assumed to resolve to an exception object, not an executable built-in UML function. Supply an actual model expression in JSON, e.g. `{"exceptionValues":{"DataError":"dataErrorObject"}}`. Values are restricted to 55 characters.
- Exception-handler type is shown on the lightning connection and recorded on the exception input. No ordinary edge leaves the handler body. See §12.3.23.
- This is a static notation renderer; it neither evaluates values nor verifies their object types. No claim of full UML conformance. Existing limitations on mixed swimlanes/catch and complex layout remain.
