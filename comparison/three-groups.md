# 三組比較與合併紀錄（Group I × frankgdi × Alan0920）

日期：2026-12-04　｜　整理：P03（Potato）＋ Claude Code

| 組別 | Repository | 比較時的 commit |
|---|---|---|
| Group I（本組） | `julie0128ni/pretty-activity-diagrams`，`final-app/` | main 上的 C-4，加上本分支的合併修改 |
| frankgdi | https://github.com/frankgdi/activity-diagram | `e155ed8`（V7） |
| Alan0920 | https://github.com/Alan0920/process-algebra-activity-diagram | `a019bcd` |

## 1. 方法（可重現）

- **共同輸入**：[`tests/shared-cases.json`](../tests/shared-cases.json) 的 9 個案例，涵蓋老師評分的 7 類，再加上 T8 用來檢查 Q-1 的終止符號對應。三組輸入的 process algebra 完全相同；frankgdi 的定義欄位把 `kind` 改名為 `type`，Alan0920 的工具沒有定義欄位。
- **執行**：
  - 先把兩組 repo clone 到同一個資料夾，再執行 `python comparison/capture_three_groups.py <資料夾>`。腳本用 Chrome 打開兩組的網頁，逐一填入輸入並截圖；也截兩組自己的範例，以及 final-app 讀入 frankgdi JSON 後的畫面。
  - 本組的截圖由 `python comparison/capture.py final` 產生。
  - 每次執行的狀態訊息和使用的 commit 記錄在 [`screenshots/three-groups-results.json`](screenshots/three-groups-results.json)。
- **判斷依據**：老師說明 §3「UML elements」、§4「distinctions」（含第 118 行：C 不應自動畫成 final node）、§5「professional」。所有結論都來自截圖。

## 2. 共同案例結果

| 案例 | 類別 | Group I final-app | frankgdi | Alan0920 |
|---|---|---|---|---|
| T1 `i1 . i2 . i3 . ◉` | 1 基本 | ✅ [圖](screenshots/final/T1-basic.png) | ⚠️ ◉ 畫成 Activity Final [圖](screenshots/frank/T1-basic.png) | ✅ 可解析 [圖](screenshots/alan/T1-basic.png) |
| T2 alt + loop(1,3) | 2 分支/迴圈 | ✅ [圖](screenshots/final/T2-decision-loop.png) | ✅ 迴圈回邊繞到外側，`{loop 1,3}` 約束 [圖](screenshots/frank/T2-decision-loop.png) | ❌ 語法錯誤（不支援 alt、loop） |
| T3 fork×3 + join[cond] | 3 並行 | ✅ [圖](screenshots/final/T3-concurrency.png) | ✅ [圖](screenshots/frank/T3-concurrency.png) | ❌ 不支援 fork |
| T4 3 條泳道 | 4 泳道 | ✅ [圖](screenshots/final/T4-swimlanes.png) | ✅ 正交繞線、整齊 [圖](screenshots/frank/T4-swimlanes.png) | ❌ 不支援群組語法 |
| T5 物件節點 + pins | 5 物件流 | ✅ pin 與物件流 [圖](screenshots/final/T5-object-flow.png) | ⚠️ 有物件節點，但沒有 pin [圖](screenshots/frank/T5-object-flow.png) | ⚠️ 畫成三個 action，`o1` 也被當成 action；沒有定義欄位，所以標籤是 id [圖](screenshots/alan/T5-object-flow.png) |
| T6 accept/ref/send | 6 特殊 action | ✅ [圖](screenshots/final/T6-special-actions.png) | ✅ 耙子符號很小，壓在圓角上 [圖](screenshots/frank/T6-special-actions.png) | ❌ 不支援 ref |
| T7a interrupt | 7 進階 | ✅ 閃電從 accept event 拉出，位置在區域邊界 [圖](screenshots/final/T7a-interrupt.png) | ⚠️ 閃電畫在受保護的 action 和 handler 之間，accept event 只用一條無箭頭的線接到 action [圖](screenshots/frank/T7a-interrupt.png) | ❌ |
| T7b catch | 7 進階 | ✅ exception pin、handler 不接出口 [圖](screenshots/final/T7b-exception.png) | ❌ 錯誤：「catch requires a matching raise」 | ❌ |
| T8 `fork(i1 . 0, i2 . ◉, ([activityFinal]: i3 . ◉))` | Q-1 | ✅ Flow、Flow、Activity [圖](screenshots/final/T8-terminals.png) | ⚠️ Flow、**Activity**、Activity [圖](screenshots/frank/T8-terminals.png) | ❌ 不支援 fork |
| **合計** | | **9/9** | **8/9 畫出，其中 4 個有語意問題** | **2/9 可解析** |

## 3. 各組特色（看各組自己的範例）

**frankgdi**（`parser.js` 約 22 KB、`renderer.js` 約 8 KB，壓縮成很長的單行；附 Node smoke test `tests.js`）

- 最大的特色是**多維度分區（named partition dimensions）**：`swimlanes["Role": …], swimlanes["Phase": …]`，標題分兩層，只畫有用到的組合。[own-15](screenshots/frank/own-15.png)
- **帶座標的 JSON 格式**和本組的 Diagram Model 幾乎相同：節點座標是中心點，edge 帶完整的 `points`，泳道和區域座標是左上角。[own-08](screenshots/frank/own-08.png)
- 版面整齊，繞線正交，loop 回邊繞到外側（V7）。[own-04](screenshots/frank/own-04.png)、[own-13](screenshots/frank/own-13.png)
- 有中文和英文長標籤換行、縮放、PNG 匯出和列印。
- 語意上的問題：
  - ◉ 畫成 Activity Final，與老師的表格不符；他們的 README 也自己標註「暫定」。
  - 最外層 `C` 不畫任何節點。
  - catch 一定要有對應的 raise 才能畫；raise 畫成一般 action 加上 «raiseException» 字樣。[own-10](screenshots/frank/own-10.png)

**Alan0920**（模組拆成 tokenizer/parser/diagramBuilder/layout/renderer，共約 500 行）

- parser **只支援 `.` 和 `>>` 串成的純順序**。其他圖都來自手寫的 AST JSON（`tests/*.json`），不是從 process algebra 產生的。
- 線條大多是斜線：[own-alternative](screenshots/alan/own-alternative.png) 裡 Reject order 的線穿過 Send confirmation 的方框；[own-swimlanes](screenshots/alan/own-swimlanes.png) 的終止節點壓在泳道邊界上。
- 有 pin、accept 和 send 的符號。[own-advanced](screenshots/alan/own-advanced.png)

## 4. 合併決策

**以 Group I 的 final-app 為基底。** 三組中只有它能從 process algebra 畫出全部 7 類，終止與延續的語意也依照老師的表格與說明第 118 行。

| 來源 | 採用的內容 | 在 final-app 的位置 |
|---|---|---|
| frankgdi | **多維度分區**：語法相同，畫法相同（每個用到的組合一欄，上下堆疊標題） | `src/builder.js` 的 `declareDimensions`、`dimensionLane`；範例「Partition dimensions (Role × Phase)」「… with notinlane」；圖鑑新增一格 |
| frankgdi | **讀取他們的帶座標 JSON**：直接貼上，或呼叫 `PrettyAD.interop.importModel(json)`，保留他們的座標和繞線，改用我們的符號繪製 | `src/interop.js`；網頁「Diagram model JSON」分頁可載入 5 個轉換範例；轉換結果見 [`screenshots/interop/`](screenshots/interop/) |
| frankgdi | 他們的 5 個模型（08、09、10、13、15），當作轉換層的回歸測試 | `examples/foreign-models.js`（附來源 commit），`tests/run-tests.js` 第 6 節 |
| Alan0920 | 沒有採用程式碼：parser 能力是三組中最少的，其他功能 final-app 都已涵蓋。他們的 5 個測試情境（sequential、alternative、parallel、swimlanes、advanced）在 final-app 的範例中都有對應 | — |

**沒有採用的做法：**

- frankgdi 的「◉ = Activity Final」和「catch 一定要有 raise」：與老師的表格及 UML ExceptionHandler 語意不符。
- frankgdi 的 interrupt 畫法：閃電應從 accept event 拉出，不是從受保護的 action 拉出。
- Alan0920 的 AST JSON 格式：裡面沒有座標，無法當作 layout 介面。

**合併後的驗證：**

- `node final-app/tests/run-tests.js`：123 項全過，比合併前多 19 項，其中多維度分區 7 項、轉換層 9 項，其餘是兩個新範例自動加入的檢查。
- `python final-app/tests/screenshot_examples.py`：34 個範例都符合預期。

## 5. 給另外兩組的整合方式

- **已經有帶座標的 JSON（frankgdi 格式）**：在 final-app 的「Diagram model JSON」分頁直接貼上，或在程式裡呼叫 `PrettyAD.interop.importModel(json).model`，再交給 `PrettyAD.renderActivityDiagram(model, container)` 畫圖。
- **只想用我們的 parser 和 layout**：呼叫 `PrettyAD.renderFromProcessAlgebra(source, context, container)`。frankgdi 的 15 個 algebra 範例（01–07、09–16）都可以直接畫，包括他們會拒絕的 catch；但他們的 ◉ 在我們這邊會畫成 Flow Final（依 Q-1）。
- **想用自己的 layout**：輸出本組的 Diagram Model（[`final-app/README.md`](../final-app/README.md) 的 Diagram Model 一節），座標必填，`points` 可省略，省略時由我們自動繞線。

## 6. 尚待決定

1. **◉ 的對應要三組一致。** 本組依老師的表格把 ◉ 畫成 Flow Final；frankgdi 畫成 Activity Final。合併時請拿老師的表格跟他們確認。
2. **最外層 `C` 的畫法。** 本組畫成標示 `C` 的 connector；frankgdi 不畫任何節點。兩者都符合「不畫成 final node」，選哪一種要三組一起決定（本組 Q-2）。
3. **畫面還要人工檢查。** 請用 `final-app/tests/index.html` 頁首列出的檢查項目，看過新增的兩個多維度分區範例，以及 `screenshots/interop/` 裡的 5 張轉換結果。
