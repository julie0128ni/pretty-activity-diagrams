# Pretty Activity Diagrams — final application

A static, browser-based renderer that turns an activity-diagram process algebra expression into a professional UML activity diagram: white background, black drawing, correct UML symbols, arrowheads that touch their targets, labels that stay readable.

Group I final version. It is built on P02's modular structure and adds features ported from P01 plus new ones; see [`../comparison/README.md`](../comparison/README.md) for why.

## Contents

1. [How to run](#how-to-run)
2. [Supported grammar](#supported-grammar)
3. [Supported UML elements](#supported-uml-elements)
4. [Interaction definitions (JSON)](#interaction-definitions-json)
5. [Architecture](#architecture)
6. [API](#api)
7. [Diagram Model](#diagram-model)
8. [Example inputs](#example-inputs)
9. [Testing](#testing)
10. [Assumptions (need instructor confirmation)](#assumptions-need-instructor-confirmation)
11. [Known limitations](#known-limitations)
12. [Integration instructions](#integration-instructions)

## How to run

There is no build step and nothing to install.

- **Double-click `index.html`** to open it in Chrome, Edge or Firefox. It uses plain `<script>` tags, so it also works from `file://`.
- Or serve the folder: `python -m http.server 8000` in `final-app/`, then open <http://localhost:8000/>.

Pages:

| Page | Purpose |
|---|---|
| `index.html` | Renderer. Pick an example or type process algebra plus definitions JSON, then press **Render** (or Ctrl+Enter). Export SVG/PNG, print. The **Diagram model JSON** tab draws a model supplied from outside. |
| `gallery.html` | Symbol gallery (assignment test 14). Every supported element is drawn from a Diagram Model. |
| `tests/index.html` | Browser test report. Renders every example, with a list of checks a human can do on each. |

## Supported grammar

This is the activity-diagram subset of the instructor's grammar (`../assignment.md`, Appendix 1). Syntax that belongs only to sequence or state-machine diagrams, such as `seq`, `opt`, `neg`, `pseudo` and `entry`, is rejected with a message saying so.

| Syntax | Meaning | Drawn as |
|---|---|---|
| `i . s`, `i strict s` | action, then s | Action node + control flow |
| `s >> s` | sequence | control flow |
| `s alt s`, `s alt [g1, g2] s` | alternatives | Decision with guards … Merge |
| `s par s` | concurrency | Fork … Join |
| `fork(e, e, …)` | explicit fork | Fork bar (branches must later meet a `join`) |
| `join`, `join[cond]` | synchronisation | Join bar, `{joinSpec = cond}` |
| `(loop(min,max)[cond]: e)` | loop | Merge → Decision `[cond]` → body → backward flow; `[else]` exit; bounds `{min = …, max = …}` |
| `ref A` | reference | CallBehaviorAction (rake symbol). Never expanded, so recursion is safe |
| `raise["E"]` | raise exception | action "raise E" with an exception input pin, no normal successor |
| `0`, `◉` | end this flow | Flow Final |
| `C`, `©` | continue in the enclosing process | no node; top level: a connector circle labelled `C` (never a final node) |
| `([activityFinal]: …)` | | `0` / `◉` inside become Activity Final |
| `([swimlanes["A","B"]]: …)`, `swimlanes["G": "A","B"]`, `swimlanes[object]` | partitions, named group, object partitions | Swimlanes with headers; nesting inside `inlane` gives nested partitions |
| `inlane["A"]`, `inlane["G": "A"]`, `notinlane["A"]` | placement | node placed in that partition (constraints are not drawn as nodes) |
| `swimlanes["Role": "A","B"], swimlanes["Phase": "P","Q"]` in one group | partition dimensions | each action chooses one partition per dimension (`inlane["Role": "A"], inlane["Phase": "P"]`, or `notinlane` leaving one). Only the combinations used are drawn, as nested partitions with stacked headers "Role: A" › "Phase: P" |
| `([interrupt[i: e]]: …)` | interruptible region | dashed region, AcceptEventAction `i` inside, lightning interrupting edge to `e` |
| `([accept[i: e]]: …)` | accept event | AcceptEventAction `i` (no incoming edge) followed by `e` |
| `([catch["E": e]]: …)` | exception handler | protected node (or «structured» node), lightning exception edge labelled E to the handler's exception input pin |

Different chain operators must be separated by parentheses: `(i1 . C) >> ((i2 . C) alt (i3 . C))`.

## Supported UML elements

Action, CallBehaviorAction, AcceptEventAction, accept time event (hourglass), SendSignalAction, raise-exception action, Object node (`name : Type`, `[state]`), Central buffer «centralBuffer», Data store «datastore», input/output pins (named, typed, on any side), Initial, Activity Final, Flow Final, continuation connector, Decision, Merge, Fork and Join (horizontal or vertical, with join specification), control flow, object flow, interrupting edge, exception-handler edge, interruptible region, structured activity node «structured», partitions (swimlanes), named partition groups, nested partitions, partition dimensions (stacked headers), notes with dashed anchors, guards, loop constraints.

## Interaction definitions (JSON)

Labels, kinds, pins, lanes and notes come from the definitions, never from extra algebra syntax (assignment §7).

```json
{
  "interactions": {
    "i1": "Receive Order",
    "i2": { "label": "Pay", "kind": "action", "lane": "Customer", "guard": "paid",
            "inputs": ["order : Order"], "outputs": [{ "name": "receipt", "type": "Receipt" }],
            "note": "Card or invoice" },
    "o1": { "label": "order", "kind": "object", "type": "Order", "state": "paid" }
  },
  "objectFlows": [
    { "from": "i1", "fromPin": "order", "to": "i3", "toPin": "order",
      "object": { "label": "order", "type": "Order", "kind": "object" } }
  ],
  "notes": [{ "text": "Kept for 7 years", "attachTo": "i3" }]
}
```

- `kind` is one of `action` (default), `call`, `accept`, `acceptTime`, `send`, `object`, `centralBuffer`, `dataStore`.
- An object node written in the algebra (`i1 . o1 . i2 . C`) turns the adjacent flows into object flows. They attach to the pin with the same name, or to the only pin; without pins the shorthand notation is used.
- `objectFlows` describe flows that do not follow the control order: several pins, flows that skip actions, and direct pin-to-pin flows (leave out `object`).
- A context without `"interactions"` is read as the interactions map itself. This keeps P02's format working, and `"type": "accept"` keeps P01's format working.

## Architecture

```
process algebra ─► parser.js ─► AST ─► builder.js ─► semantic Diagram Model ─► layout.js ─► positioned Diagram Model ─► renderer.js ─► SVG
                                                         (+ layoutTree)                         ▲
                                         another group's model (with coordinates) ──────────────┘
```

| File | Responsibility |
|---|---|
| `src/text.js` | Deterministic text width and wrapping (Arial metrics), so layout matches in browser and Node |
| `src/parser.js` | Tokenizer and recursive-descent parser → AST; errors with line and column |
| `src/symbols.js` | One definition per UML element: size, outline shape, SVG drawing, pins; `register()` adds new kinds |
| `src/model.js` | Diagram Model format and `validateModel()` |
| `src/geometry.js` | Attachment points on each outline, orthogonal routes (loop back/exit gutters, bypasses, object and exception flows), lightning positions, bounds |
| `src/builder.js` | Semantics: AST + definitions → nodes, edges, regions, partitions, notes and a `layoutTree`. No coordinates |
| `src/layout.js` | Structured top-to-bottom layout, swimlane columns, bar sizing, side object nodes, regions, notes, routing |
| `src/renderer.js` | Draws a positioned model as SVG; completes missing sizes and routes for external models |
| `src/api.js` | Public functions |
| `src/interop.js` | Converts positioned JSON from other groups' renderers to our Diagram Model (today: frankgdi/activity-diagram) |
| `app.js`, `gallery.js` | Pages (UI only) |

Everything lives in one global namespace, `PrettyAD`. The files are plain scripts that also load in Node (`src/node-entry.js`).

## API

```js
const ast   = PrettyAD.parseProcessAlgebra(source);                // throws ParseError (line, column, position)
const sem   = PrettyAD.buildActivityDiagram(ast, context);         // semantic model, no coordinates
const model = PrettyAD.layoutDiagram(sem);                         // positioned model
const svg   = PrettyAD.renderActivityDiagram(model, container);    // SVG element (or markup string without container)

// all in one; errors carry err.stage = 'parse' | 'build' | 'layout' | 'render'
const { model, svg, warnings } = PrettyAD.renderFromProcessAlgebra(source, context, container);

PrettyAD.model.validateModel(model);         // -> [] or a list of problems
PrettyAD.interop.importModel(json);          // -> { format, model, warnings }; converts frankgdi/activity-diagram JSON
PrettyAD.symbols.register('myKind', { shape: 'rect', measure, draw });   // extend without touching other modules
```

## Diagram Model

This is the contract between layout and renderer, and between our renderer and other groups. Coordinates are SVG user units. For nodes and notes `x`/`y` is the **center**; for regions and partitions it is the **top-left** corner.

```js
{
  version: 1, width?, height?,
  nodes:  [{ id, kind, label, x, y, w?, h?, type?, state?, keyword?, joinSpec?, orientation?, lane?,
             pins?: [{ id, name, type?, dir: 'in'|'out', side?: 'left'|'right'|'top'|'bottom', offset?, role?: 'exception'|'value' }] }],
  edges:  [{ id, kind: 'control'|'object'|'interrupt'|'exception', source, target,   // node or region id
             sourcePin?, targetPin?, guard?, constraint?, label?,
             points?: [[x,y], …],      // full polyline (used as given)
             waypoints?: [[x,y], …],   // interior bends only; endpoints are put on the outlines
             lightning?: [x,y] }],
  regions:    [{ id, kind: 'interruptible'|'structured', label?, x, y, w, h, members?, pins? }],
  partitions: [{ id, label, x, y, w, h, headerH, parent? }],
  notes:      [{ id, text, x, y, attachTo? }]
}
```

Only `id`, `kind`, `x` and `y` are required for nodes. Sizes, routes and canvas size are completed by the renderer. `examples/examples.js` → `sampleModel` is a hand-written example; the **Diagram model JSON** tab in `index.html` renders it.

## Example inputs

`examples/examples.js` has 34 examples, grouped by the assignment's seven evaluation categories plus annotations and invalid input. They include every test T1–T15 from `../assignment.md` (Appendix 2). A few:

```text
i1 . i2 . i3 . ◉
i1 . ((i2 . C) alt [gift wrap, no wrap] C) >> i3 . C
fork(i1 . C, i2 . C) >> join[ready] >> (i3 . ◉)
([swimlanes["Customer", "Shop"]]: ([inlane["Customer"]]: i1 . C) >> ([inlane["Shop"]]: ([swimlanes["Sales", "Warehouse"]]: ([inlane["Sales"]]: i2 . C) >> ([inlane["Warehouse"]]: i3 . C))) >> ([inlane["Customer"]]: i4 . C))
([interrupt[i4: i5 . C]]: i1 . C >> (loop[more items]: i2 . C) >> i3 . C)
([catch["DataError": i3 . C, "Timeout": i4 . i5 . C]]: i1 . i2 . C) >> i6 . C
```

## Testing

```
node final-app/tests/run-tests.js                 # 123 checks, no dependencies
python final-app/tests/screenshot_examples.py      # real Chrome: every example + gallery, PNGs in tests/screenshots/
```

`run-tests.js` checks:

- **Parser:** valid and invalid input, error positions.
- **Semantics:** ◉/©/C/activityFinal, decision vs merge, fork vs join, join specification, loops, references, swimlanes, nested and object partitions, notinlane, interrupt, catch/raise, object flows and pins, notes.
- **Geometry, for every example:** each arrow tip lies on the target's outline or pin, every segment is horizontal or vertical, no nodes overlap, every node stays inside its partition and region, nothing falls outside the canvas, no NaN.
- **Renderer:** white background, black lines, escaped labels, external models (with and without supplied points), model validation, registering a new symbol.
- **Partition dimensions:** nesting and order, required choice per dimension, notinlane, ambiguity, `lane` in definitions.
- **Interop:** five models exported from frankgdi/activity-diagram (`examples/foreign-models.js`) convert, validate and render with their routes kept; headers, guards, joinSpec, exception pins and interrupts are mapped.

The screenshot script needs Python Playwright and Chrome. It fails when an example does not behave as expected or the page logs an error. Visual quality still needs a person: `tests/index.html` lists concrete checks.

## Assumptions (need instructor confirmation)

1. `0` and `◉` → Flow Final; `C` and `©` → continuation; `activityFinal` turns `0`/`◉` in its scope into Activity Final. This follows the instructor's table, recorded as groupctl Q-1.
2. A continuation at the **top level** continues into the enclosing process, which is outside the diagram. The assignment says `C` must not be drawn as a final node, so the open flow ends in a UML activity-edge connector (a small circle labelled `C`). The choice of the connector symbol is ours. (Earlier versions drew an Activity Final; changed after the C-2 reviews.)
3. `par` adds a Join after its branches. If a `par` branch ends with `0`/`◉`, only the continuing branches meet at the join, and a warning is shown.
4. A loop is drawn test-first: Merge → Decision `[cond]` → body → back to the Merge, with `[else]` leaving. Bounds appear as the constraint `{min, max}`, and no counter actions are invented. When no condition is given, the guard reads `[repeat]`.
5. `catch`: the handler's completion replaces the protected node's completion (UML ExceptionHandler semantics), so no edge leaves the handler and the flow continues from the protected node. A multi-action protected body becomes a «structured» node. If the protected body and every handler end in `0`/`◉`, the catch has no normal exit, and anything sequenced after it is reported as unreachable.
6. `raise["E"]` is an action labelled "raise E" with an exception input pin. UML defines no special shape for RaiseExceptionAction, so none is invented.
7. `accept[i: e]` (without interrupt) is drawn as an AcceptEventAction with no incoming edge, followed by `e`, and merged with the main flow.
8. `swimlanes[object]` takes its partitions from the `lane` values in the definitions.
9. `activityFinal` changes only the termination symbols (`0`, `◉`) inside its scope. A `C` inside the scope is still a continuation, so `([activityFinal]: i1 . C) >> i2 . C` flows from `i1` to `i2` (instructor's table: C = successful continuation). P02's candidate instead ends the activity at such a group; Q-2 asks the group to confirm.

## Known limitations

- The layout is a simple structured layout, not an optimiser (out of scope per the assignment). Very wide diagrams with lanes can have long horizontal edges, and edges can cross other edges. They never cross nodes in the tested examples, but this is not guaranteed in general.
- Partition dimensions are drawn as nested columns (one column per used combination), the same convention as frankgdi/activity-diagram. A two-axis grid (rows × columns) is not drawn.
- Converted foreign JSON keeps the other group's coordinates. Their layout is drawn with our symbols, so spacing can differ from our own layout.
- `inlane` with several partitions (multiple membership) is rejected.
- Expansion regions, parameter sets, pre/postconditions and loop nodes with setup/test/body compartments are not implemented. They are not in the assignment's list.
- Text width comes from Arial metrics. With a different installed font, the labels can be slightly narrower or wider than the boxes were sized for.

## Integration instructions

- **Use our whole pipeline:** load the files in `src/` in the order `text, parser, symbols, model, geometry, builder, layout, renderer, api` (and `interop` to accept other groups' JSON), then call `PrettyAD.renderFromProcessAlgebra(source, context, container)`.
- **Supply your own structure or layout:** build a Diagram Model and call `PrettyAD.renderActivityDiagram(model, container)`.
  - Give only coordinates, and we route the edges. Give `points` or `waypoints` to fix the routes.
  - Call `PrettyAD.layoutDiagram(model)` first if you have structure but no coordinates.
- **Already have positioned JSON from frankgdi/activity-diagram?** Paste it into the *Diagram model JSON* tab, or call `PrettyAD.interop.importModel(json).model` and render that.
- **Node.js:** `const AD = require('./final-app/src/node-entry.js')`. `renderActivityDiagram` then returns SVG markup.
- Nothing depends on the HTML pages. The renderer only needs the model and, optionally, a container element.

### Static diagram label wrapping

Long identifiers without spaces are split in a forward pass using the same
integer font advances as textWidth. A single character wider than the available
space occupies its own line. Supplementary CJK code points stay intact.
This does not guarantee that multi-code-point grapheme clusters stay together.

Run node final-app/tests/run-tests.js from the repository root for 128 checks,
including a 10,001-character identifier and a narrow supplementary CJK label.
Run python tests/run_all.py with Python Playwright and Chrome for the full suite.
There is no compilation step. Optional TypeScript 5 checkJs analysis of the
application scripts reports existing typing errors and is not a passing check.
