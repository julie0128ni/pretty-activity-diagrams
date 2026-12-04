# Pretty Activity Diagrams — Assignment

> This file holds the instructor's current assignment text (sections A and B, verbatim apart from removed
> image-link debris), followed by the instructor's process algebra grammar and the group's development test
> list carried over from the previous version of this file (appendices). Updated by P03 on 2026-12-04.

## A. Instructor's summary

The assignment for this group is to create a program in the web browser that takes a given process algebra and displays the activity diagram. So the process algebra syntax that isn't for activity diagrams, that part they don't need to implement. But you give a process algebra that is for activity diagrams and they can draw it so that it looks nice. All of the nice bells and whistles of how a diagram diagram looks. It's static. They don't change the diagram, but it needs to display looking nice. They don't have to think about how to most-perfectly arrange the nodes and things like that. That's not the job of this group. The job of this group is to make it look professional and nice, a white background, black drawing, and no shortcuts, really looks proper. And what that means is there's all the different special kinds of nodes and they display professionally. This includes forks, joins, swimlanes, etc. With the labels in the nodes. But it is static, the group doesn't need to be able to move or change things dynamically.

## B. Student Assignment: Professional UML/SysML Activity Diagram Renderer

### 1. Your assignment

Your group will develop a **web-browser application that takes a process algebra expression and displays it as a professional UML/SysML Activity Diagram (AD).**

Your primary responsibility is the **visual representation of the diagram**.

The larger project uses process algebra to describe system behavior and eventually generate several different diagrams, including Activity Diagrams, State Machine Diagrams, and Sequence Diagrams. Your group is responsible specifically for making the Activity Diagrams look correct and professionally drawn.

The goal is not merely to produce something resembling a flowchart. Your program should produce diagrams that look as though they came from a professional UML/SysML modeling tool.

Reference: [On the Execution and Runtime Verification of UML Activity Diagrams (mdpi.com)](https://www.mdpi.com/2674-113X/4/1/4) — example of activity-diagram conventions: actions, decisions, forks, joins, arrows, and swimlanes.

### 2. What your program must do

Your program will run in a web browser using HTML and JavaScript.

It will receive an activity-diagram-compatible process algebra expression, together with any necessary interaction definitions and diagram information.

It must recognize the elements described by the process algebra and display their proper UML Activity Diagram representations.

For example, the process algebra might contain:

```
i1 . i2 . i3 . ◉
```

Your program should display a sequence of actions connected by arrows, with properly formatted action nodes and an appropriate final node.

A more complicated expression might contain an alternative:

```
i1 . ((i2 . C) alt (i3 . C))
```

Here, the diagram needs a decision point, two alternative paths, and the appropriate connections.

Other expressions can contain parallel branches, explicit forks and joins, loops, interruptible regions, and swimlanes.

Your job is to display all of these correctly.

### 3. UML elements you must support

Your renderer should handle the important visual elements of UML/SysML Activity Diagrams, not just the simplest ones.

| Diagram element      | Expected visual appearance                                    |
| -------------------- | ------------------------------------------------------------- |
| Action node          | Rounded rectangle, with action label centered inside          |
| Initial node         | Small, solid black circle                                     |
| Activity final       | Black circle enclosed by another circle (bullseye)            |
| Flow final           | Circle containing an X                                        |
| Decision node        | Diamond, with guarded outgoing paths                          |
| Merge node           | Diamond, with incoming alternative flows                      |
| Fork node            | Thick black horizontal or vertical bar                        |
| Join node            | Thick black bar, with incoming synchronization flows          |
| Control-flow edge    | Solid line with a properly drawn arrowhead                    |
| Object node          | Rectangle containing the object's name, type, or state        |
| Input/output pins    | Small rectangles attached to action nodes                     |
| Object-flow edge     | UML-style connection between pins and object nodes            |
| Swimlane             | Partitioned region with clear boundaries and labels           |
| CallBehaviorAction   | Proper action representation, with call-behavior notation     |
| Accept-event action  | UML accept-event symbol with the event label                  |
| Send-signal action   | UML send-signal symbol                                        |
| Interruptible region | Dashed-outline region, with proper interrupting-edge notation |
| Exception handler    | Appropriate handler connections and labels                    |

These are distinct notations. In particular, a fork is not a decision, a join is not a merge, and a flow final is not the same as an activity final (omg.org).

There are also additional visual details your program should handle, including central buffers, data stores, structured activity regions, loops, nested partitions, guard labels, join conditions, and notes or annotations when provided.

Your program should be designed so that supporting another UML node type does not require rewriting the entire rendering system.

### 4. How the process algebra relates to the drawing

You do not need to implement the entire process algebra grammar. Other groups may be working on other diagram types and on the complete process algebra interpreter.

For your group, the important constructs include:

| Process algebra                 | Activity Diagram interpretation                         |
| ------------------------------- | ------------------------------------------------------- |
| `i`                             | Action represented by the interaction                   |
| `.` or `>>`                     | Sequential flow                                         |
| `alt`                           | Alternative paths, often using decision and merge nodes |
| `par`                           | Concurrent flows                                        |
| `fork(...)`                     | Explicit branching into concurrent flows                |
| `join[cond]`                    | Synchronization, including a join condition             |
| `loop`                          | Repeated activity, with backward control flow           |
| `ref A`                         | Call to a referenced activity, where applicable         |
| `0` or `◉`                      | Termination of the current flow                         |
| `C` or `©`                      | Successful continuation to the enclosing process        |
| `activityFinal`                 | Termination of the entire activity                      |
| `interrupt[...]`                | Interruptible activity region                           |
| `accept[...]`                   | Accept-event actions associated with a region           |
| `catch[...]`                    | Exception-handling structure                            |
| `raise[...]`                    | Exception-raising behavior                              |
| `swimlanes[...]`                | Activity partitions                                     |
| `inlane[...]`, `notinlane[...]` | Action placement in partitions                          |

A few distinctions are particularly important.

**Fork versus join:** A fork creates concurrent flows, while a join synchronizes incoming flows. A join can have a condition specifying the required synchronization.

**Decision versus merge:** A decision chooses among alternative paths. A merge combines alternative incoming paths without waiting for all of them. You should not draw a join where a merge is intended.

**Flow final versus activity final:** A flow final ends only the arriving flow; other concurrent flows can continue. An activity final terminates the entire activity.

**Continuation versus termination:** `C` indicates that execution continues into an enclosing process. It should not automatically be drawn as a final node.

These distinctions affect the interpretation of the process algebra and must be preserved in the diagram.

### 5. How to make the diagrams professional

This is the central focus of your assignment.

- **White background and black drawing**
- **Consistent shapes, lines, and typography**
- **Correct UML symbols rather than approximations**
- **Precise arrow endpoints and readable labels**

I recommend using **SVG (Scalable Vector Graphics)** for the drawing.

SVG is well suited to this assignment because it provides precise vector shapes, crisp lines, text, arrowheads, and scalable diagrams directly in the web browser.

For example, your rendering system might offer functions such as:

```
drawAction(...)
drawInitialNode(...)
drawActivityFinal(...)
drawFlowFinal(...)
drawDecision(...)
drawMerge(...)
drawFork(...)
drawJoin(...)
drawControlFlow(...)
drawObjectFlow(...)
drawSwimlane(...)
drawInterruptibleRegion(...)
```

These are illustrative names, not a prescribed program design.

Each drawing function should understand the geometry and styling rules for its own UML element.

For example, `drawAction` should handle the rounded rectangle, its border, the internal label, text wrapping, and any attached input/output pins.

`drawJoin` should handle the black synchronization bar, its orientation, incoming and outgoing connections, and optional join specification.

`drawSwimlane` should handle partition boundaries, partition labels, and the drawing of content inside those partitions.

An important requirement is **text and edge quality**. Arrowheads should connect cleanly to shapes rather than entering the shapes. Labels should not overlap borders or disappear under arrows. Long action names should fit neatly inside their nodes.

Line widths, corners, labels, and spacing should be consistent throughout the drawing.

### 6. What your group does NOT have to implement

There are important parts of the overall system that are outside your assignment.

You do not need to implement:

- The complete process algebra grammar for Sequence Diagrams and State Machine Diagrams.
- The full operational semantics or flattened Interaction Transition Graph (ITG).
- Advanced automatic graph layout that finds the most aesthetically pleasing arrangement of every node.
- Interactive dragging, resizing, editing, or rearranging of diagram elements.
- Animation, simulation, or execution of the activity.
- Cross-diagram consistency checking.

This is a **static renderer**, not a diagram editor.

You still need to understand the relationships between nodes so that you draw the correct connections. But you do not have to solve the difficult optimization problem of finding the best possible layout.

To separate the responsibilities cleanly, I suggest an architecture like this:

**Activity-compatible process algebra** — Interactions, operators, and attributes
→ **Parser and diagram structure** — Identifies actions, control nodes, edges, regions, labels
→ **Your professional SVG renderer** — Draws nodes, borders, arrows, labels, pins, swimlanes
→ **Finished static Activity Diagram**

Your group needs enough parsing and translation to demonstrate a complete working application. However, I would keep the diagram representation separate from the actual SVG drawing code.

That way, another group can eventually provide the diagram structure and layout information, while your renderer simply draws it professionally.

For testing, you can use straightforward fixed or supplied node positions. The important thing is that your renderer can draw correctly at those positions. This includes placing edges, labels, and shapes in relation to one another.

### 7. Interaction definitions and diagram metadata

The process algebra contains interaction identifiers such as `i1`, `i2`, and `i3`.

But the action labels need to come from the interaction definitions.

For example:

```
i1 = Receive Order
i2 = Validate Payment
i3 = Ship Product
```

The diagram should display the meaningful action names, not just `i1`, `i2`, and `i3`.

For activity diagrams, interactions may also contain input and output parameters, data types, and other information needed to draw pins and object flows.

Object-flow connections, object nodes, and exact node positioning may require separate structural or presentation metadata.

You should **not invent additional process algebra syntax merely to specify where a node should be drawn**. Coordinates, dimensions, and edge-routing points belong in the rendering or layout data.

This separation is important for integrating your work into the larger project.

### 8. How your work will be evaluated

Your finished application should demonstrate several diagrams of increasing complexity.

**Testing checklist**

1. **Basic actions** — Initial node, several actions, arrows, final node
2. **Decisions and loops** — Guarded branches, merges, backward flows
3. **Concurrency** — Forks, parallel actions, joins, join conditions
4. **Swimlanes** — Multiple partitions with flows crossing between them
5. **Object flows** — Input/output pins, object nodes, object connections
6. **Special actions** — Activity calls, accepted events, signals
7. **Advanced regions** — Interruptible regions, exceptions, nested or structured behavior

For every test case, we will examine both whether the diagram represents the given process algebra correctly and whether it looks professional.

An implementation that only draws action boxes and basic arrows will not be considered complete, even if those boxes look attractive.

Conversely, the ability to render a large graph is not particularly impressive if the specialized UML symbols are missing or incorrectly drawn.

A useful additional deliverable is a gallery of example diagrams, including cases that test every supported node type.

### 9. Recommended implementation approach

I suggest dividing your work into three major pieces.

**First: diagram representation.** Establish a JavaScript data structure representing the nodes, edges, labels, regions, and other objects that need to be displayed. Implement the Activity Diagram subset of the parser or an adapter that produces this structure.

**Second: symbol rendering.** Build a reusable drawing function for every UML element. Test the appearance of each symbol individually, including its labels and connection points.

**Third: diagram integration.** Combine the symbols into complete diagrams, including connecting arrows, swimlane boundaries, nested regions, and labels. Test increasingly complex examples.

You can divide this work among group members. For example, one person might implement the specialized node shapes, another might implement edges and labels, and another might focus on partitions and compound regions. The final program must integrate them consistently.

### 10. The standard of success

Imagine a user supplies a process algebra describing an activity involving several steps, alternative decisions, parallel activities, synchronization, data objects, and different organizational responsibilities.

Your program should produce a diagram that a systems engineer would recognize as a proper UML Activity Diagram.

It should be clean, readable, and visually consistent, with the correct symbols in the correct relationships.

**The challenge for your group is not to build the smartest automatic layout algorithm. It is to build a high-quality renderer that knows how to draw everything that belongs in an Activity Diagram.**

That is the contribution your group makes to the larger project.

For notation references, the [OMG UML specification](https://www.omg.org/spec/UML/ISO/19505-2/PDF) and [Sparx Systems Activity Diagram tutorial](https://sparxsystems.org/resources/tutorials/uml2/activity-diagram.html) are useful starting points.

---

# Appendix 1 — Instructor's process algebra grammar (carried over from the previous version)

以下為教師提供的完整修訂版 Process Algebra Grammar：

```text
name ::= '"' string '"'
expr ::= s | chain
chain ::= s '>>' s { '>>' s }*
chain ::= s 'alt' { '[' cond, cond ']' }? s { 'alt' s }*
chain ::= s 'par' s { 'par' s }*
s ::= '0' | '◉' | 'C' | '©'
s ::= iss ( '.' | 'strict' ) s
iss ::= i { 'seq' i }*
s ::= 'ref' A
s ::= 'raise' '[' name ']'
s ::= 'fork' '(' expr ',' expr { ',' expr }* ')'
s ::= 'join' { '[' cond ']' }?
s ::= 'pseudo' '(' ( pseudo1 | pseudo2 | pseudo3 | pseudo4 ) ')'
s ::= ( 'entry' | 'exit' | 'do' ) '(' ( i | expr ) ':' expr ')'
s ::= '(' { '[' attribs ']:' }? expr ')'
attribs ::= { attrib { ',' attrib }* }?
attrib ::= SMDattrib | ADattrib | SDattrib
SMDattrib ::= name | 'defer' '[' e { ',' e }* ']' | 'invariant' '[' cond ']'
ADattrib ::= 'activityFinal'
ADattrib ::= ( 'interrupt' | 'accept' ) '[' i ':' expr { ',' i ':' expr }* ']'
ADattrib ::= 'catch' '[' name ':' expr { ',' name ':' expr }* ']'
ADattrib ::= 'swimlanes' '[' { name ':' }? ( 'object' | ( name { ',' name }* ) ) ']'
ADattrib ::= ( 'inlane' | 'notinlane' ) '[' { name ':' }? name { ',' name }* ']'
s ::= '(' CFtype ':' expr ')'
CFtype ::= 'neg' | 'critical'
CFtype ::= ( 'opt' | 'break' | 'assert' ) '[' cond ']'
CFtype ::= ( 'ignore' | 'consider' ) '[' i { ',' i }* ']'
CFtype ::= 'loop' { '(' { min ',' }? max ')' }? { '[' cond ']' }?
pseudo1 ::= 'terminate'
pseudo2 ::= ( 'initial' | 'shallowH' | 'deepH' | 'join' | 'entryP' | 'exitP' ) { ':' expr }?
pseudo3 ::= ( 'choice' | 'junction' ) ':' expr { ',' expr }*
pseudo4 ::= 'fork' ':' expr ',' expr { ',' expr }*
```

本組不需要實作完整文法，只需要實作與 Activity Diagram 相關的語法及共用行為運算子。

不得任意修改教師提供的 Process Algebra Grammar。

若語法的語意、Interaction 定義格式或資料來源尚未明確定義，應保留可擴充介面，並將暫時採用的假設記錄在 README 中。

---

# Appendix 2 — Development test cases (group list, carried over from the previous version)

### Test 1：Basic Sequential Flow

```text
i1 . i2 . i3 . ◉
```

檢查基本動作節點、連線、初始及終止表示。

### Test 2：Alternative Branches

```text
i1 . (
    ((i2 . C) alt (i3 . C))
    >>
    (i4 . ◉)
)
```

檢查 Decision、Merge 與 Continuation。

### Test 3：Guarded Alternative

```text
(i1 . C) alt [approved, rejected] (i2 . C)
```

檢查 Guard Label 與分支的正確對應。

### Test 4：Parallel Execution

```text
((i1 . C) par (i2 . C))
>>
(i3 . ◉)
```

檢查並行流程、同步結構與後續流程。

### Test 5：Fork and Join

```text
fork(i1 . C, i2 . C, i3 . C)
>>
join
>>
(i4 . ◉)
```

檢查三個以上的並行分支及 Join Node。

### Test 6：Conditional Join

```text
fork(i1 . C, i2 . C)
>>
join[ready]
>>
(i3 . ◉)
```

檢查 Join Specification。

### Test 7：Swimlanes

```text
([swimlanes["Customer", "System"]]:
    ([inlane["Customer"]]: i1 . C)
    >>
    ([inlane["System"]]: i2 . C)
    >>
    ([inlane["Customer"]]: i3 . ◉)
)
```

檢查分區標題、Action 所屬分區與跨分區連線。

### Test 8：Interruptible Region

```text
([interrupt[i3: i4 . C]]:
    i1 . i2 . C
)
```

檢查虛線區域、中斷事件與中斷流程。

### Test 9：Accept Event

```text
([accept[i2: i3 . C]]:
    i1 . C
)
```

檢查事件接收圖形與相關流程。

### Test 10：Exception Handling

```text
([catch["PaymentError": i2 . C]]:
    raise["PaymentError"]
)
```

檢查例外名稱及處理流程。

### Test 11：Process Reference

```text
ref PaymentProcess >> (i1 . ◉)
```

檢查流程引用及後續流程。

### Test 12：Activity Final Attribute

```text
([activityFinal]: i1 . ◉)
```

檢查 Activity Final Attribute 的作用範圍與正確終止表示。

### Test 13：Nested Expressions

```text
i1 . (
    ((i2 . C) alt (i3 . C))
    >>
    ((i4 . C) par (i5 . C))
    >>
    (i6 . ◉)
)
```

檢查複合結構及巢狀流程。

### Test 14：Complete Symbol Gallery

使用 Diagram Model 建立包含所有支援 UML 元件的測試畫布。

檢查各元件的形狀、文字、線條、邊界與連接點。

### Test 15：Invalid Input

```text
fork(i1 . C, i2 . C
```

檢查錯誤處理及提示訊息。

以上測試為依照目前文法設計的開發測試案例，最終預期圖形應與教師定義的正式語意核對。

---

