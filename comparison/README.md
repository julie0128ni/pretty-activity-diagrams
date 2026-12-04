# P01 vs P02 比較紀錄與整合決策（P03）

> 三組（Group I、frankgdi、Alan0920）的比較與合併見 [three-groups.md](three-groups.md)。

日期：2026-12-04　｜　比較者：P03（Potato）＋ Claude Code　｜　比較基礎：main @ 2a47a14（P01 = `candidates/P01/activity-renderer` V13，P02 = C-1 `candidates/P02/activity-diagram-renderer` V3.5）

## 1. 方法（可重現）

- 共同測試輸入：[`tests/shared-cases.json`](../tests/shared-cases.json)。對應老師評分清單的 7 類，另加 T8 檢查 Q-1 的終止符號對應。三版的 process algebra 完全相同；metadata 只換成各版能讀的格式（P01 `{interactions:…}`，P02 扁平物件）。
- 執行方式：`python comparison/capture.py`。這支腳本在本機開 HTTP server，用 Playwright 驅動 Chrome，在三個頁面（P01、P02、final-app）逐一填入輸入、按繪圖，然後對 SVG 截圖。
- 結果：截圖放在 [`screenshots/<p01|p02|final>/`](screenshots/)，狀態訊息放在 [`screenshots/results.json`](screenshots/results.json)。
- `screenshots/p02/` 是 **C-1 原始版本** 的畫面，拍攝時間在本分支修正 P02 的 ◉／© 對應之前，T1、T8 的錯誤是修正前的狀態；修正後 P02 自己的測試另有驗證（見 §4）。
- 判斷依據：老師說明的 §3「UML elements」、§4「distinctions」、§5「professional」。判斷都來自實際截圖，不是只看程式碼。

## 2. 逐案結果

| 案例 | 類別 | P01 | P02 | final-app |
|---|---|---|---|---|
| T1 `i1 . i2 . i3 . ◉` | 1 基本 | ✅ 正確（◉→Flow Final） | ⚠️ ◉ 畫成 Activity Final（與老師表格不符） | ✅ |
| T2 alt + loop(1,3) | 2 分支/迴圈 | ✅，但 loop 自己發明 `count7 := 0` 等計數器 action，不在 algebra 中 | ✅ 繞線清楚；頂層 C 的流程直接結束在最後一個節點，看不出是「延續」 | ✅ merge→decision、回邊、[else] 出口、`{min,max}` 約束；頂層 C 畫成標示 `C` 的 connector |
| T3 fork×3 + join[cond] | 3 並行 | ✅ joinSpec 壓在 join 右端分支線上 | ✅ joinSpec 位置佳 | ✅ |
| T4 3 條泳道 | 4 泳道 | ✅ | ✅ | ✅ |
| T5 物件節點 + pins | 5 物件流 | ✅ pin 上下排列、直線，最乾淨 | ⚠️ pin 在左右兩側，物件流要繞一圈 | ✅（採 P01 的上下 pin 擺法） |
| T6 accept/ref/send | 6 特殊 action | ⚠️ ref 的耙子符號超出外框 | ✅ | ✅ |
| T7a interrupt | 7 進階 | ✅ 閃電在區域邊界上 | ⚠️ 閃電畫在區域內，不是在「離開區域」的位置 | ✅（採 P01 的做法） |
| T7b catch | 7 進階 | ✅ handler 不再接出口（符合 UML），但結構化區域內多畫了 initial node | ⚠️ handler 完成後接 merge（不符合 UML exception handler 語意） | ✅ |
| T8 `fork(i1 . 0, i2 . ◉, ([activityFinal]: i3 . ◉))` | Q-1 | ✅ Flow、Flow、Activity | ❌ Flow、**Activity**、Activity | ✅ Flow、Flow、Activity |

兩版都能畫出全部 7 類。主要差異在 UML 語意的正確性和細節品質。

| 面向 | P01 | P02 |
|---|---|---|
| 架構 | ES modules；parser/graph/renderer，但 graph.js 混合語意與排版 | 拆成 tokenizer/parser/builder/layout/geometry/symbols/renderer，**模組最清楚** |
| 語意 | Q-1 對應正確；catch 語意正確；loop 自創計數器 | ◉/© 對應錯誤（已在本分支修正）；catch 接 merge |
| 防呆 | **錯誤面板、標示階段、前往欄位、輸入變更即清除舊圖** | 只有一行訊息 |
| 圖鑑 | 無 | **有符號圖鑑** |
| 對外介面 | 無公開 model 格式 | 有 Diagram JSON，但 builder 同時決定座標，別組無法只提供 layout |

## 3. 決策

**以 P02 的模組化架構為骨架**，移植 P01 的優點：Q-1 對應、catch 語意、interrupt 閃電位置、上下 pin 的物件流、錯誤面板與防呆。頂層 C 原本也照 P01 畫成 Activity Final，但這違反作業說明「C 不應自動畫成 final node」，C-2 審查後改成 connector（見 §6）。

在 final-app 裡新增：

- **獨立的 Diagram Model。** builder 只負責語意，layout 只負責座標，renderer 只負責畫圖。別組可以直接給 model 和座標，也可以附上繞線點。
- Note／註解、多 pin 物件流（`objectFlows`）、巢狀泳道與具名群組、`swimlanes[object]`。
- 完整符號圖鑑、32 個範例（含老師的 T1–T15）、104 項 Node 自動測試（含「箭頭端點落在目標外框上」等幾何檢查），以及瀏覽器截圖測試。

程式以可讀格式重寫，沒有直接複製壓縮成一行的原始碼；各模組的來源在 [`final-app/README.md`](../final-app/README.md) 的 Architecture 一節。

**被捨棄的做法：**

- P01 的 loop 計數器 action：algebra 裡沒有這些 action，畫出來會誤導讀者。
- P02 的「© 拒絕轉換」：已被 Q-1 的回答取代。
- P02 的 handler → merge：不符合 UML exception handler 語意。
- 兩版的「多維泳道組合欄位」：不是 UML 的正交表示，final-app 改成明確拒絕並給出提示。

## 4. 對候選版本的修改

- `candidates/P02`：依 Q-1 修正 `◉` → Flow Final、`©` → continuation，`activityFinal` 範圍內的終止符號才是 Activity Final。P02 原本有一個測試寫死「© 必須被拒絕」，這是 Q-1 之前的暫定假設，已改為驗證新對應，理由寫在測試註解中。P02 自己的 smoke test 為 87/87 通過。
- `candidates/P01`：未修改。

## 5. 尚待人工確認

1. 請在 `final-app/index.html` 逐一切換範例，依 `final-app/tests/index.html` 頁首列出的 6 項具體檢查確認畫面。
2. 頂層 `C` 用 connector 圓圈表示、loop 採先判斷再執行的形式，這兩點的畫法是本組的選擇，需要向老師確認（見 final-app README 的 Assumptions）。

## 6. C-2 審查後的修正（C-2 的後續版本）

- P01 審查：頂層 `C`／`©` 被畫成 Activity Final，違反作業說明第 118 行「It should not automatically be drawn as a final node」。已改為 UML activity-edge connector（標示 `C` 的小圓圈），不再產生 final node。
- P02 審查：catch 的受保護區和所有 handler 都以 `0` 結束時，仍產生正常出口，後面的 action 會被錯誤地連到。已修正為沒有出口，後續 action 會被回報為無法到達。
- 兩點都已補上回歸測試（`final-app/tests/run-tests.js`）。
- `tests/run_all.py`：沒有安裝 Python Playwright 時，final-app 的瀏覽器步驟標示 SKIPPED 並說明原因；P02 的 smoke test 只需要 Chrome／Edge，照常執行（C-3 審查後修正）。
- `screenshots/final/` 已用 connector 版本重新截圖（C-3 審查指出原本的截圖還是 C-2 的畫面）；`screenshots/p01`、`screenshots/p02` 維持原始候選版本的畫面。
- `AD.kinds.CONTROL_KINDS` 補上 `connector`，並新增測試確認每個符號種類都有分類（C-3 審查）。
