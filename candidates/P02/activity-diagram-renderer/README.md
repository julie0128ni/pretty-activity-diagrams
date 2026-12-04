# UML Activity Diagram Renderer — V3.5 模組化版

此版本由既有 V3.5 單一 HTML 拆分而來；只調整程式組織方式，不增加正式範例，也不改動程序代數的映射或排版演算法。

## 執行方式

1. 完整解壓縮 ZIP，保留所有子資料夾。
2. 使用 Chrome 或 Edge 開啟根目錄 `index.html`。本專案使用一般 script 標籤及本機 CSS，不需要 npm、外部套件或網路服務。
3. 選擇原有的 12 個範例或自行輸入 Process Algebra 及 Interaction definitions JSON，再按「生成活動圖」。
4. 可使用「匯出 SVG」「列印」「符號圖鑑」。若瀏覽器政策不允許本機檔案載入，且電腦有 Python，可在專案根目錄執行 `python -m http.server 8000`，使用瀏覽器開啟 `http://localhost:8000/`。

## 模組責任與介面

| 檔案 | 責任 |
| --- | --- |
| index.html | 網頁介面及依序載入模組 |
| style.css | 網頁 CSS（活動圖本身仍採黑白 SVG） |
| main.js | 讀取輸入、呼叫各模組、更新 UI、圖鑑及匯出 |
| src/tokenizer.js | tokenize()、splitTop()；字串與 Token 分割 |
| src/ast.js | AST_TERMINALS、terminalAST()、chainAST()；共用 AST 建構方式 |
| src/parser.js | Parser；遞迴下降解析器 |
| src/diagramBuilder.js | Builder；建立節點、連線、延續出口、例外區域及泳道；解析資料流端點 |
| src/layout.js | 量測文字、節點大小、位移、泳道配置 prepare() |
| src/geometry.js | pinPoint()、exceptionPoint()、anchor()、barPort()、routeEdge()；連線幾何 |
| src/symbols.js | SVG DOM helpers 與 drawNode()；各 UML 符號 |
| src/renderer.js | renderGraph()；整合區域、連線、標籤及節點，回傳 SVG DOM |
| examples/*.json | 原有 12 個正式範例的獨立 JSON |
| examples/examples.js | 相同的 12 個範例，以一般 JS 載入；避免本機 fetch JSON 的限制 |
| tests/ | 獨立測試頁及自動測試，不出現在正式下拉選單 |

核心呼叫方式（瀏覽器中各模組載入後）：

```js
const ast = new Parser(processAlgebra).parse();
const diagram = new Builder(interactionDefinitions).finish(ast);
const svg = renderGraph(diagram);
document.getElementById('canvas').replaceChildren(svg);
```

`renderGraph()` 內部會呼叫 `prepare()`；勿在外部重複呼叫 `prepare()` 再傳入，以免泳道位置重複計算。

### AST 資料結構

AST 為一般 JavaScript 物件，不需要 class 實例。

- `prefix`: `{type:'prefix', id, next}`
- `sequence` / `alt` / `par`: `{type, branches, guards}`
- `fork`: `{type:'fork', branches}`
- `join`: `{type:'join', cond}`
- `loop`: `{type:'loop', cond, bounds, body}`
- `ref` / `raise`: `{type, name}`
- `group`: `{type:'group', attrs, body}`
- 終止與延續：`{type:'continue'|'flowFinal'|'activityFinal'|'unresolved'}`

### Diagram JSON

`Builder.finish()` 回傳包含 `nodes`、`edges`、`regions`、`lanes`、`lanePaths`、`laneItems`、`laneGroup`、`w`、`h`、`entry`、`exits`、`pending`、`warnings` 的物件。

- node: `id`、`type`、`label`、`lines`、`x`、`y`、`w`、`h`；依種類另有 `interaction`、`inputs`、`outputs`、`lane` 等。
- edge: `source`、`target`；依種類另有 `kind`、`label`、`sourcePin`、`targetPin`、`routeX`、`sourceRegion`、`targetRegion` 等。
- region: `type`、`members`、`x`、`y`、`w`、`h` 等。
- `x`、`y` 在 node 是中心點，在 region 是左上角；尺寸以 SVG 使用者座標表示。

這是現有 V3.5 的內部介面，不是已由老師核准的跨組共同資料標準。Builder 仍同時負責結構化初始定位；layout.js 負責共用量測及後續泳道配置。此次拆檔沒有重寫兩者的資料契約。各檔案透過一般 script 的全域作用域共享函式；不是原生 ES Modules。

### 範例檔案

正式選單使用 examples/examples.js；獨立 JSON 與其內容相同。若日後經老師同意修改正式範例，應同步更新 JSON 與 JS。可使用 Node.js 執行 `node examples/sync-examples.cjs`，依原有檔名及順序重新產生 examples.js。

## 測試

開啟 `tests/index.html` 可執行 parser、builder、renderer 三組自動檢查，結果顯示於頁面上。`tests/results.json` 是本次實測紀錄。

本次在 Chromium 中以相同順序內嵌載入拆分後的 CSS/JS 驗證（測試環境禁止 file:// 與本機 HTTP 導覽，未直接驗證雙擊及 HTTP 外部資源載入）。85/85 個檢查通過；12 個正式範例及 14 個額外回歸案例的 AST、Diagram JSON、SVG DOM 序列化、狀態訊息皆與拆分前的 V3.5 相同，符號圖鑑相同。這些檢查不代表已完成所有 UML 語意及任意圖形避障驗證。

## 支援的文法及現有限制

支援 .、strict、>>、alt、par、fork、join、loop、ref、raise、swimlanes、inlane、notinlane、interrupt、accept、catch、activityFinal 的既有子集。

- 終止與延續（依老師說明，groupctl Q-1 已回答）：`0`、`◉` → Flow Final；`C`、`©` → continuation；`activityFinal` 屬性範圍內的 `0`、`◉` → Activity Final。
- `par` 採正常完成後同步；`fork` 不自動同步。部分空分支、終止分支、特殊組合會明確拒絕。
- `loop` 次數範圍以標籤呈現，未建立完整計數器語意。
- `catch` 複合範圍採展開式結構化表示；未驗證完整 UML 執行語意。
- 巢狀分區可表示，多維泳道使用組合式階層欄位，不是正式正交多維排版。
- 資料流目前使用相鄰 Object Node 與唯一同名 Pin 配對，未做完整 UML 型別檢查。
- 不支援 SD/SMD 專屬語法、動態拖曳、動畫、ITG 語意驗證或任意圖形最佳化排版。

以上限制沿用 V3.5，請與老師確認正式語意。
