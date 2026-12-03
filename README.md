# Pretty Activity Diagrams — groupctl 協作起始包

本包保留上週 G-99 的 groupctl.py 及原始 AI 協作規則，沒有舊 Git 歷史、成員、事件、FINAL、遠端網址或候選程式。需 Git、Python 3.10+；應用程式依賴由組員按實際版本安裝。

## 1. 由一位組員初始化（只做一次）

在 GitHub 建立空白 private repository，不要勾選 README、LICENSE 或 .gitignore。邀請另外兩位組員並授予寫入權限；groupctl 需要直接寫 main 的權限。

解壓本包，用 VS Code 開啟 pretty-activity-diagrams。先將老師的正式任務要求貼進 assignment.md。PowerShell 執行：

```powershell
git init -b main
git add .
git commit -m "Initialize project files"
$repo = Read-Host "GitHub repository URL"
git remote add origin $repo
$group = Read-Host "Actual group ID"
python tools/groupctl.py init --group-id $group --assignment assignment.md
```

若已有確定可在各分支執行的共用測試，最後一行可改為（以 npm test 為例，並非預設設定）：

```powershell
python tools/groupctl.py init --group-id $group --assignment assignment.md --test-command "npm test"
```

二選一，不可重複 init。工具會建立 .group 並推送 main。若 Git 要求設定身份，先用 `git config user.name "你的名稱"` 與 `git config user.email "你的 Git email"`，再重試失敗的 Git 步驟。若 init 已建立本機 .group 但 push 失敗，修好遠端或權限後執行 `git push -u origin main`，不要重做 init。

## 2. 三位組員各自加入

另外兩人 clone 新 GitHub repo；初始化者直接使用目前資料夾。

```powershell
$repo = Read-Host "GitHub repository URL"
git clone $repo pretty-activity-diagrams
cd pretty-activity-diagrams
```

每位組員只執行一次自己的身份設定：

```powershell
$id = Read-Host "Person ID (P01/P02/P03)"
$name = Read-Host "Your display name"
python tools/groupctl.py join $id --name $name
python tools/groupctl.py status
```

## 3. 放入兩個已完成版本

P01 執行 `python tools/groupctl.py branch version-a`，然後把版本 A 的原始碼放入 `candidates/P01/`。P02 執行 `python tools/groupctl.py branch version-b`，再將版本 B 原始碼放入 `candidates/P02/`。不要帶入內層 .git、node_modules、虛擬環境、金鑰或 .env。P03 負責共同測試及評比，執行 `python tools/groupctl.py branch comparison`。

在各自專案中開啟 Codex、Claude Code 或 Gemini CLI，先讀 AGENTS.md，然後輸入：

> 請閱讀 AGENTS.md、README.md 與 .group/assignment/assignment.md。先 SYNC、STATUS，依照本週任務與我的分工工作。檢查程式，建立可重現測試，commit 後在乾淨狀態 TEST，再依 PUB 流程發布。不得偽造測試證據或自行合併 main。

## 4. 測試與整合

本包不設定假測試：兩套程式尚未提供。沒有預設 test_commands 時，可以用 `python tools/groupctl.py test run --cmd "實際可執行的測試指令"`；請將測試腳本納入 commit，並與組員協商適用於各分支及 main 的測試。測試應在乾淨的隔離 worktree 可執行；若需安裝依賴，使用已提交的可重現測試腳本處理。只有測試真正不可用且經人類同意，才可依 AGENTS.md 使用 --allow-untested；失敗測試不能略過。

- `SYNC` / `STATUS`：取得協作進度。
- `PUB`：發布已 commit 且通過測試的成果；記下實際 Change ID。
- `REV C-n`：交叉審查；P03 用相同圖例比較兩個版本，將證據及決策寫入 comparison/。
- `INT C-n`：經組員同意後由整合者在最新 main 整合候選版本與比較紀錄。候選目錄分開保留；選定基礎版本放 final-app/，另開分支移植優點，逐項 TEST、PUB、REV、INT。
- `TEST main`：完整驗證最終成果，包括實際圖形的人工可讀性檢查。
- `FINAL`：依 AGENTS.md 產生候選報告，確認報告 SHA-256 後正式發布。不要讓 AI 代替人類確認。

C-n 是工具實際產生的編號，可用 `python tools/groupctl.py change list` 查看。以上大寫指令是給本機 AI 的簡寫，不是 PowerShell 指令。

## 目錄

- tools/groupctl.py：上週原始工具（未修改）
- agent/GROUP_COLLAB.md、AGENTS.md、CLAUDE.md、GEMINI.md：原始 AI 規則
- assignment.md：待填老師規格
- candidates/P01、P02：兩套候選程式
- comparison：測試比較與整合決策
- final-app：最終整合版本
- tests：本週共用測試
- .group：執行 init 後才會產生
