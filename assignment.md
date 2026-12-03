# Pretty Activity Diagrams

## 老師的正式任務規格

# Pretty Activity Diagrams
## 1. Project Objective｜專案目標

開發一套運行於 Web Browser 的 UML/SysML Activity Diagram Renderer。

使用者輸入符合指定文法的 Process Algebra，程式解析其內容，並將其轉換成正確、完整且具有專業視覺品質的 UML Activity Diagram（活動圖）。

本專案著重於 Activity Diagram 的視覺呈現與 UML 標準符號的正確性，而非最佳化節點排列、互動式編輯或系統行為模擬。

最終產出的圖表應具有專業 UML 建模工具的品質，而不是一般的流程圖。

---

## 2. Project Requirements｜基本需求

- 使用 HTML、CSS、JavaScript 開發。
- 能直接在 Web Browser 中執行。
- 接收 Process Algebra 文字作為輸入。
- 支援 Activity Diagram 所需的 Process Algebra 語法。
- 將 Process Algebra 轉換為 Activity Diagram。
- 建議使用 SVG 進行圖形繪製。
- 採用白色背景、黑色線條與黑色文字。
- 正確呈現所有適用的 UML Activity Diagram 特殊符號。
- 支援具有多個分支、巢狀結構及 Swimlanes 的複雜活動圖。
- 圖表為靜態呈現，不需要提供互動式節點編輯功能。
- 程式應具有模組化架構，方便其他組別進行整合。

---

## 3. Process Algebra Grammar｜語法規範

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

## 4. Supported Syntax｜應支援的語法

### 4.1 Basic Interaction

支援 Interaction 識別字，例如：

```text
i1 . i2 . i3 . ◉
```

將每個可呈現為 Activity Action 的 Interaction 轉換成對應的動作節點，並依照行為順序建立連線。

若有 Interaction Table，應顯示實際的動作名稱、參數或相關資訊，而不只是 i1、i2、i3。

### 4.2 Sequential Execution

支援：

```text
.
strict
>>
```

例如：

```text
(i1 . C) >> (i2 . C) >> (i3 . ◉)
```

依照 Process Algebra 的順序建立 Control Flow。

不同運算子的語意應遵循原始 Process Algebra 定義，不應僅因為圖形相似便認定所有運算子完全等價。

### 4.3 Alternative Execution

支援：

```text
alt
```

以及 Guard Condition：

```text
alt [cond1, cond2]
```

例如：

```text
(i1 . C) alt [approved, rejected] (i2 . C)
```

應正確繪製：

- Decision Node
- Alternative Branches
- Guard Labels
- Merge Node（需要時）

不得將 Alternative Branches 畫成 Parallel Branches。

### 4.4 Parallel Execution

支援：

```text
par
```

例如：

```text
((i1 . C) par (i2 . C)) >> (i3 . ◉)
```

應正確呈現並行活動及其必要的同步與後續流程。

不得將並行活動畫成互斥的選擇分支。

### 4.5 Fork and Join

支援：

```text
fork(expr, expr, ...)
join
join[cond]
```

應支援兩個以上的分支。

Fork Node 用於建立多個並行流程，Join Node 用於同步多個流程。

Fork 與 Join 都應使用 UML 標準的粗黑色橫條或直條。

若 Join 含有條件，應在適當位置顯示 Join Specification。

### 4.6 Termination and Continuation

處理以下終止及延續符號：

```text
0
◉
C
©
activityFinal
```

必須正確區分：

- Process Termination
- Flow Final
- Activity Final
- Continuation

其中，C 表示連接至外層流程的延續部分，不應直接畫成 Activity Final Node。

其他終止符號的確切對應應依照教師所定義的 Process Algebra 語意實作，不得自行將所有符號視為相同的結束節點。

### 4.7 Swimlanes

支援：

```text
swimlanes["Lane1", "Lane2"]
swimlanes["Group": "Lane1", "Lane2"]
swimlanes[object]

inlane["Lane1"]
notinlane["Lane1"]
```

應正確呈現：

- 多個 Activity Partitions。
- Swimlane 標題。
- Swimlane 分隔線。
- 動作節點所屬的 Swimlane。
- 跨 Swimlane 的控制流程。
- 具名的分區群組。
- Object-based Partitions（具備相關資料時）。
- 巢狀分區（如模型中存在）。

inlane 與 notinlane 屬於分區限制資訊，不應直接畫成 Action Node。

### 4.8 Interruptible Activity Region

支援：

```text
interrupt[i1: expr]
```

應繪製：

- Interruptible Activity Region。
- 虛線區域邊框。
- 區域內的活動節點。
- Interrupting Edge。
- 對應的中斷事件及處理流程。

中斷流程不得使用一般分支的視覺符號取代。

### 4.9 Accept Event

支援：

```text
accept[i1: expr]
```

應使用 UML AcceptEventAction 的標準圖形，並顯示事件名稱及後續流程。

### 4.10 Exception Handling

支援：

```text
raise["ExceptionName"]
catch["ExceptionName": expr]
```

應正確呈現例外事件、Exception Handler 及其相關連線。

raise 的圖形表示應依照 Interaction 或 Activity Action 的定義決定，不應任意創造非 UML 標準符號。

### 4.11 Process Reference

支援：

```text
ref A
```

應能呈現對其他活動或流程的引用。

若語意對應 CallBehaviorAction，應使用相應的 UML 表示方式。

應能處理尚未展開的流程引用，避免遇到遞迴引用時無限展開。

### 4.12 Nested Expressions

支援多層括號及不同運算子的組合，例如：

```text
i1 . (
    ((i2 . C) alt (i3 . C))
    >>
    ((i4 . C) par (i5 . C))
    >>
    (i6 . ◉)
)
```

應正確辨識：

- Expression Scope
- Nested Alternatives
- Nested Parallel Processes
- Continuations
- Attributes

不得使用單純的字串切割方式處理所有巢狀語法。

---

## 5. UML Visual Elements｜UML 圖形元素

Renderer 應具備以下 UML 圖形元件的繪製能力。

| Element | Visual Requirement |
|---|---|
| Initial Node | 實心黑色圓形 |
| Action Node | 圓角矩形，內部顯示動作名稱 |
| Activity Final Node | 外圓及內部實心黑圓 |
| Flow Final Node | 圓形內部包含 X |
| Decision Node | 菱形，具有帶條件的輸出分支 |
| Merge Node | 菱形，合併替代流程 |
| Fork Node | 粗黑色橫條或直條 |
| Join Node | 粗黑色橫條或直條 |
| Control Flow | 黑色實線及箭頭 |
| Object Flow | 連接 Object Node 或 Pin 的有向連線 |
| Object Node | 矩形，內部顯示物件資訊 |
| Input Pin | 附著於 Action Node 的小矩形 |
| Output Pin | 附著於 Action Node 的小矩形 |
| Activity Partition | 具有清楚標題及邊界的分區 |
| CallBehaviorAction | 具有正確呼叫行為表示的 Action Node |
| AcceptEventAction | UML 標準凹形事件接收符號 |
| SendSignalAction | UML 標準凸形訊號發送符號 |
| Interruptible Region | 圓角虛線區域邊框 |
| Interrupting Edge | UML 標準中斷連線 |
| Exception Handler | UML 標準例外處理連線 |
| Central Buffer | 標示中央緩衝區的 Object Node |
| Data Store | 標示資料儲存的 Object Node |
| Structured Activity Node | 具有正確邊界與內部活動的結構化節點 |
| Activity Frame | 活動圖外框及標題 |
| Guard Label | 顯示於對應連線旁的條件 |
| Join Specification | 顯示於 Join Node 附近的同步條件 |

所有圖形應使用正確的 UML 標準表示方式。

對於無法直接由目前 Process Algebra Grammar 推導的元素，例如 Object Node、Pin、Data Store，應由 Interaction Table 或外部 Diagram Model 提供必要資料。

不得為了支援圖形而自行新增與教師文法不相容的 Process Algebra 語法。

---

## 6. Visual Design Requirements｜視覺設計規範

### 6.1 Color

- Background：White (#FFFFFF)
- Node Fill：White (#FFFFFF)
- Stroke：Black (#000000)
- Text：Black (#000000)
- Fork / Join：Black (#000000)
- Initial Node：Black (#000000)

圖表本身不得依賴漸層、陰影、彩色卡片、裝飾性圖示或其他不符合 UML 標準的視覺效果。

### 6.2 Typography

- 使用清楚、一致的字體。
- Action Label 在節點內適當對齊。
- 支援長文字自動換行。
- 節點大小應足以容納文字。
- Guard Label 不得超出畫布或被其他圖形遮蔽。
- Swimlane Header 應具有一致的文字大小與位置。
- 支援 Unicode，包括中文與 Process Algebra 特殊符號。

### 6.3 Nodes

- 所有相同類型的節點具有一致的視覺風格。
- 圓角、邊框及線條粗細應維持一致。
- Decision 與 Merge 必須使用正確的菱形。
- Fork 與 Join 必須使用粗黑色同步條。
- Final Node 必須正確區分 Flow Final 與 Activity Final。
- 不得使用 Emoji 或普通文字代替 UML 特殊圖形。

### 6.4 Edges

- 箭頭應正確指向目標節點。
- 連線起點與終點應位於正確的節點邊界。
- 不得直接穿入 Action Node 的中心。
- 箭頭大小應一致。
- 支援水平、垂直及折線連線。
- Guard Condition 應靠近其對應的分支。
- 特殊連線應使用對應的 UML 標準圖形。

### 6.5 Diagram Presentation

- 圖表應完整顯示，不得被畫布截斷。
- 節點與文字不得互相重疊。
- 圖表應具有適當留白。
- Swimlanes 與 Regions 應涵蓋所屬節點。
- 支援不同尺寸的圖表。
- SVG 放大後應維持清晰。

不要求進行全域最佳化排列，但在給定合理座標時，Renderer 必須正確且完整地繪製圖表。

---

## 7. System Architecture｜系統架構

建議將程式拆分為以下處理階段：

```text
Process Algebra Input
          |
          v
       Tokenizer
          |
          v
        Parser
          |
          v
Abstract Syntax Tree (AST)
          |
          v
 Activity Diagram Builder
          |
          v
     Diagram Model
          |
          v
 Basic / External Layout
          |
          v
      SVG Renderer
          |
          v
 Professional Activity Diagram
```

### 7.1 Tokenizer

負責辨識：

- Keywords
- Interaction Identifiers
- Operators
- Quoted Strings
- Conditions
- Attributes
- Parentheses
- Commas
- Special Symbols

### 7.2 Parser

將 Token 轉換為 Abstract Syntax Tree。

應能處理多層巢狀結構、運算子、流程引用及 Activity Diagram Attributes。

### 7.3 Activity Diagram Builder

將 AST 轉換為適合繪圖的 Diagram Model。

負責：

- 建立 Action Nodes。
- 建立 Decision / Merge Nodes。
- 建立 Fork / Join Nodes。
- 處理 Process Continuations。
- 建立 Control Flow Edges。
- 保留 Swimlane 資訊。
- 保留 Interruptible Region 資訊。
- 保留 Guard 與 Exception Handler 資訊。

建議透過 Inferred Nodes 建立 Process Algebra 中隱含的控制結構，而不是要求使用者手動指定所有節點。

不需要展開完整的 Interaction Transition Graph。

### 7.4 Diagram Model

使用獨立的 JavaScript 資料結構儲存圖形資訊。

建議包含：

```text
DiagramModel
├── nodes
├── edges
├── swimlanes
├── regions
├── annotations
└── metadata
```

Node 應具有：

```text
id
type
label
x
y
width
height
attributes
```

Edge 應具有：

```text
id
source
target
type
label
guard
points
attributes
```

這些欄位為建議的中介格式，並非教師已指定的最終整合介面。

### 7.5 Layout Adapter

負責提供 Renderer 所需要的：

- Node Coordinates
- Node Dimensions
- Edge Routing Points
- Swimlane Bounds
- Region Bounds

本組只需要提供可供展示及測試的基本排列方式。

應允許其他組別提供外部 Layout Result，避免將 Renderer 與特定 Layout Algorithm 綁定。

### 7.6 SVG Renderer

本組的核心模組。

負責將 Diagram Model 轉換為標準 UML SVG 圖形。

建議提供獨立的繪圖函式：

```javascript
drawAction()
drawInitialNode()
drawActivityFinal()
drawFlowFinal()
drawDecision()
drawMerge()
drawFork()
drawJoin()
drawControlFlow()
drawObjectFlow()
drawObjectNode()
drawInputPin()
drawOutputPin()
drawSwimlane()
drawCallBehaviorAction()
drawAcceptEvent()
drawSendSignal()
drawInterruptibleRegion()
drawInterruptingEdge()
drawExceptionHandler()
drawCentralBuffer()
drawDataStore()
drawStructuredActivity()
drawActivityFrame()
```

所有圖形元件應可獨立測試及重複使用。

---

## 8. User Interface｜使用者介面

介面應簡潔，至少包含以下功能。

### Process Algebra Input

提供文字輸入區，讓使用者輸入 Process Algebra。

### Render Button

按下按鈕後：

1. 解析輸入。
2. 建立 Diagram Model。
3. 取得基本或外部 Layout。
4. 產生 SVG Activity Diagram。
5. 顯示結果。

### Example Selector

提供內建範例，方便測試不同的 Activity Diagram 結構。

### Diagram Output

顯示產生的靜態 SVG Activity Diagram。

### Error Message

若輸入內容不合法，應提供清楚的錯誤訊息。

例如：

- Unexpected Token
- Missing Parenthesis
- Invalid Attribute
- Undefined Reference
- Unsupported Syntax
- Missing Interaction Definition

不得在解析失敗時直接產生錯誤或不完整的圖形，卻不提示使用者。

---

## 9. Suggested Project Structure｜建議檔案架構

```text
pretty-activity-diagrams/
├── index.html
├── style.css
├── app.js
├── tokenizer.js
├── parser.js
├── graph.js
├── layout.js
├── renderer.js
├── validation.js
├── examples.js
├── test.js
├── package.json
└── README.md
```

### File Responsibilities

| File | Responsibility |
|---|---|
| index.html | 使用者介面 |
| style.css | 頁面及圖表樣式 |
| app.js | 整合各個模組 |
| tokenizer.js | 詞法分析 |
| parser.js | 語法分析及 AST |
| graph.js | Diagram Model 建立 |
| layout.js | 基本排列及外部 Layout 介面 |
| renderer.js | SVG 與 UML 圖形繪製 |
| validation.js | 輸入及模型檢查 |
| examples.js | 內建測試範例 |
| test.js | 自動化測試 |
| package.json | 專案設定及測試指令 |
| README.md | 使用說明及整合文件 |

此檔案架構為建議，可依現有專案調整。

---

## 10. Testing Requirements｜測試需求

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

## 11. Out of Scope｜不需要實作的功能

本組不需要實作以下功能：

- 完整的 State Machine Diagram Renderer。
- 完整的 Sequence Diagram Renderer。
- 僅屬於其他 Diagram Type 的 Process Algebra 語法。
- 完整的 Interaction Transition Graph 展開。
- System Behavior Simulation。
- 動畫或即時執行流程。
- 拖曳節點。
- 手動移動節點。
- 互動式調整節點大小。
- 新增、刪除或編輯圖形節點。
- 最佳化 Automatic Graph Layout。
- 最佳化 Edge Routing。
- 跨 Diagram Type 的一致性檢查。
- 完整 UML 建模工具。

注意：不需要進行最佳化排列，不代表可以省略正確的節點尺寸、箭頭連接、文字顯示或 UML 圖形品質。

---

## 12. Integration Requirements｜整合需求

由於本專案將成為大型系統的一部分，程式必須方便其他組別呼叫及整合。

建議公開以下程式介面：

```javascript
parseProcessAlgebra(source, context)

buildActivityDiagram(ast, context)

layoutDiagram(diagramModel)

renderActivityDiagram(diagramModel, container)

renderFromProcessAlgebra(source, context, container)
```

應具有下列特性：

- Parser 與 Renderer 分離。
- Renderer 與 Layout Algorithm 分離。
- 不依賴特定 HTML 頁面的固定結構。
- 可接受其他組別提供的 Diagram Model。
- 可接受外部 Node Coordinates 與 Edge Routing Points。
- 不將所有功能集中於單一函式。
- 不依賴大量全域變數。
- 不修改其他組別的原始程式。
- 清楚記錄輸入、輸出與資料格式。
- 使用一致且具意義的命名方式。
- 容易替換或擴充個別模組。

---

## 13. Deliverables｜繳交成果

最終應提供：

1. 完整且可執行的 Web Application。
2. 完整原始程式碼。
3. Activity Diagram Parser 或相容的轉換介面。
4. Diagram Model 定義。
5. 可獨立使用的 SVG Renderer。
6. 基本 Layout 或測試用 Layout。
7. 完整 UML Symbol Gallery。
8. 多組 Process Algebra 測試範例。
9. 自動化測試程式。
10. README 使用及整合說明。

README 應包含：

- Project Overview
- How to Run
- Supported Grammar
- Supported UML Elements
- Architecture
- API Documentation
- Example Inputs
- Testing Instructions
- Assumptions
- Known Limitations
- Integration Instructions

---

## 14. Evaluation Criteria｜建議評估標準

| 評估項目 | 建議比例 |
|---|---:|
| UML 圖形符號正確性 | 25% |
| 圖表視覺品質 | 25% |
| Process Algebra 語法與結構處理 | 20% |
| 特殊節點及區域支援完整度 | 15% |
| 程式模組化及整合能力 | 10% |
| 測試與文件完整度 | 5% |
| Total | 100% |

評估時應優先考量圖形是否符合 UML 標準、視覺呈現是否專業，以及能否完整處理 Activity Diagram 的特殊元件。

不應因為某個版本具有較複雜的 Layout Algorithm，便認定其 Renderer 品質較高。

以上比例為組內評比建議，並非教師公布的正式配分。

---

## 15. Definition of Done｜完成標準

專案必須符合以下條件：

- 能在 Web Browser 正常執行。
- 能接收 Process Algebra 並產生 Activity Diagram。
- 能處理 Sequence、Alternative、Parallel、Fork、Join 等基本結構。
- 能正確處理 Activity Diagram Attributes。
- 能呈現 Swimlanes、Interruptible Regions、Accept Events 與 Exception Handling。
- 能正確繪製各種 UML 特殊圖形。
- 圖表採用白底黑線的專業 UML 風格。
- 文字及箭頭清楚且不被截斷。
- 支援複合及巢狀流程。
- 能處理不合法的輸入並顯示錯誤。
- 具備足夠的測試案例。
- Renderer 能夠與其他組別的程式整合。

---

## 16. Final Implementation Instructions｜最終開發指令

請根據以上規格完成一個完整、可執行、模組化的 Pretty Activity Diagrams Web Application。

請勿只提供概念說明、虛擬碼、部分程式碼或尚未實作的函式。

請實際完成各個必要模組、使用者介面、SVG Rendering、測試案例與 README。

不要使用一般 Flowchart 圖形取代 UML Activity Diagram 特殊符號。

不要將所有特殊節點簡化為矩形。

不要將重心放在複雜的 Layout Algorithm 或互動式圖形編輯。

應優先確保 UML Notation Correctness、Visual Quality、Rendering Completeness、Maintainability 與 Integration Compatibility。

完成後，執行測試並列出：

- 已實作的功能。
- 尚未支援的功能。
- 測試結果。
- 採用的技術。
- 程式架構。
- 與其他模組的整合方式。
- 所有尚待教師確認的語意或介面假設。

最終目標是產生一套真正具有專業 UML 建模工具視覺品質的 Static Activity Diagram Renderer。

## 組內建議工作流程（非老師正式規格）

保留兩個已完成的候選版本，使用共同範例與測試比較兩者；由三位組員及各自的 AI 共同決定基礎版本、移植優點，並驗證整合成果。透過 groupctl 記錄發布、審查、測試、整合與最終確認。
