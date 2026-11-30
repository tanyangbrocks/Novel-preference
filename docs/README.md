# 文件入口

專案文件很多，各自管一件事。找東西或更新前先看這張表；同一件事只在「唯一來源」更新，其他檔案只放連結，不重寫。

| 要做什麼 | 唯一來源 | 其他檔案怎麼處理 |
|---|---|---|
| 知道現在做到哪、下一步 | `實作進度.md` | 不在 HANDOFF、CLAUDE、AGENTS 重述狀態 |
| 工作規則、寫作規範 | `CLAUDE.md`（`AGENTS.md` 是給 Codex 的同內容副本，只差標題與兩處名稱） | 規則只改 `CLAUDE.md`，改完同步 `AGENTS.md` |
| 找資料放哪、欄位口徑、分母 | `docs/data-map.md` | 各面向 README 只放該面向的來源說明 |
| 需要使用者做的事 | `docs/manual-todo.md` | Word 清單由 `scripts/make_manual_checklist.py` 產生，不手改 |
| 報告改寫的計畫與故事線 | `docs/plan-report-revision.md`、`docs/storyline-report.md` | 報告章節只放最後的正文，不放過程 |
| 研究流程與停止規則 | `docs/plan-research-flow.md` | — |
| 報告大綱與渲染方式 | `docs/plan-quarto-report.md` | — |
| 課堂內容與報告使用情形 | `docs/course-notes.md`（課堂教了什麼）、`docs/course-usage-log.md`（報告用了什麼） | — |
| 決策工具與其出處 | `docs/decision-tools.md` | — |
| 寫作規範的檢查清單 | `docs/ai-writing-patterns.md`，掃描用 `scripts/check_ai_patterns.py` | — |
| 歷史完成紀錄 | `docs/history/completed.md` | 「最新完成」超過 5 筆由 `docs/archive-done.ps1` 歸檔 |
| 專案的決策背景與早期交接 | `HANDOFF.md`（早期，狀態以 `實作進度.md` 為準） | 只在決策改變時補，不追加進度 |

## 已過時、僅供查閱的文件

`docs/heading-review.md`、`docs/portfolio-style-review.md`、`docs/report-structure-review.md` 是早期的審查稿，內容已進入報告或被後續決定取代，不再更新。確認不再需要時再移到 `舊版本/`，目前不動。

## 根目錄與舊版

- 根目錄只留現行版本：規劃書、一頁大綱、三頁簡報（各 v1.4）、`實作進度.md`、`HANDOFF.md`、`CLAUDE.md`、`AGENTS.md`。
- 舊版與雜物放 `舊版本/`；2026-11-30 移入 `舊版本/根目錄雜物_20261130/`：早期交接包 zip、重複下載的 2024 年文化內容產業調查報告 PDF。
- `原創小說平台研究.pptx` 與它的鎖定暫存檔 `~$原創小說平台研究.pptx` 因為 PowerPoint 正開著而移不動，列在 `docs/manual-todo.md` F10，關閉後再移。
