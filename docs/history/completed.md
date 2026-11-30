# Completed Milestones History

Auto-archived from 實作進度.md by docs/archive-done.ps1.

| 功能 | 關鍵檔案 | 摘要 |
|------|---------|------|
| 簡報與規劃書同步 Python、查核標準、E 面向改版前的各輪修改 | `原創小說平台研究_三頁規劃簡報_v1.4.pptx／.pdf`、規劃書、一頁大綱 | 2026-11-24 至 11-25：簡報依使用者逐項指示就地修改（面向欄、候選平台小卡、六項預計產出、建議框等），規劃書與大綱改用 Python、加入證據對照表 G8、可行性查核標準表；PDF 由 `deck4.py` 從 PPTX 重產。 |
| 研究規劃書 v1.4、一頁大綱與簡報定稿前的建立 | `臺灣原創小說平台資料分析專案規劃書_v1.4.docx`、`臺灣原創小說平台研究一頁大綱_v1.4.docx` | 2026-11-23：重新生成完整 v1.4 規劃書與一頁大綱（五面向、核心與選做、四態查核）；刪除 v1.3；建立交接檔 HANDOFF.md。 |
| 資料登錄與專案資料夾整理 | `data_raw/`、`sources/source_register.csv`、`scripts/extract_codebook.py`、`面向/` 各資料夾 | 新增 data_raw（不進 git）、manifest、來源登錄表、各面向資料夾與 README；改用 Python，安裝 openpyxl。 |
| A 初步結果（2025 年消費趨勢調查） | `scripts/a_indicators.py`、`面向/A_讀者偏好與消費/A_初步結果_20261125.md`、`data_raw/taicca/` | 核對報告數字一致；文學圖書讀者的臺灣創作者閱讀比例不能回答網路小說問題；小說相關平台使用 146 人（全體 7.3%）；2025 年資料沒有文學題材偏好題，2022 年跨域報告可參考。 |
| E 可行性查核第一輪與樣本設計改為飽和取樣 | `面向/E_網路討論/E_可行性查核_20261125.md`、規劃書 6.1／8.1／2.4、一頁大綱、簡報 E 列 | PTT 與 Dcard 小說板可用瀏覽器開啟；近 12 個月談臺灣網路小說的討論很少，12 個月標準未通過，建議延長窗口並做排除最大串的敏感度檢查。 |
| 網路討論留言彙整（9 個來源） | `面向/E_網路討論/E_留言彙整_v1.docx` | 讀 PTT 6 篇、Dcard 2 篇長文與志祺七七影片（官方字幕）的改述整理，附連結、日期與跨串歸納；3 個 C_Chat 串 404 讀不到。留言裡的數字全部未驗證。 |
| 建立待辦、進度與歸檔機制 | `實作進度.md`、`docs/plan-research-flow.md`、`docs/plan-quarto-report.md`、`docs/archive-done.ps1`、`sources/collection_log.csv`、`CLAUDE.md`、`AGENTS.md` | 比照使用者 `C:\Portfolio` 專案的做法：本檔記目前狀態、最新完成與待辦；計畫一律寫成 `docs/plan-*.md`；最新完成超過 5 筆由歸檔腳本移到 `docs/history/completed.md`；新增蒐集日誌，每次蒐集先寫要回答哪個子問題，避免找資料失焦。 |
| 安裝 Jupyter 並註冊 Python 核心 | （環境，無專案檔案） | 經使用者同意，用 pip 安裝 jupyter 1.1.1（含 jupyterlab、notebook、nbclient、nbconvert、ipykernel 7.4.0），並用 `python -m ipykernel install --user` 註冊 python3 核心，供 Quarto 執行 Python 區塊。Quarto CLI 由使用者自行手動安裝，裝好後再跑 `quarto check` 與中文圖表試渲染。 |
| 檢查 Quarto 安裝並建立渲染腳本 | `scripts/render_report.ps1`、`docs/plan-quarto-report.md` | 使用者手動裝好 Quarto 1.11.9；`quarto check` 依賴全通過，但在預設暫存路徑（使用者名稱含中文）下 Lua 濾鏡因 CP950 編碼失敗（recoverEncode），把 TEMP/TMP 指到 `C:\qtmp` 即可，寫成 `render_report.ps1`（只改該次行程的環境變數）。用小報告驗證：中文路徑、Python 區塊、中文 matplotlib 圖表皆正常；PDF 用內建 Typst，不需 LaTeX。 |
| 建立 Quarto 報告骨架 | `report/_quarto.yml`、`report/index.qmd`、`report/01-motivation.qmd` 至 `10-limits.qmd`、`report/appendix.qmd`、`report/.gitignore` | 依 [docs/plan-quarto-report.md](docs/plan-quarto-report.md) 的大綱建 Quarto book：摘要（不編號）＋10 章＋附錄，每章有「這一章要回答」「預計用的證據與圖表」「資料狀態」「完成標準」。章節檔名用英文；語言設 `zh-Hant`（`zh-TW` 會出翻譯警告）；輸出 HTML、Typst PDF（Microsoft JhengHei）、DOCX，三種都渲染成功、PDF 中文正常。改順序或章名只要改 `_quarto.yml` 與對應 `.qmd`，編號與交叉引用自動更新。 |
| 報告作者與交付格式 | `report/_quarto.yml`、`docs/plan-quarto-report.md` | 作者改為「譚揚勳（臺師大企管 117）」，日期改 `today`；交付格式三種（HTML、Typst PDF、DOCX）都要做，先以 HTML 為主；三種格式重新渲染都成功，HTML 與 DOCX 已確認作者字樣。注意：每次只渲染一種格式會清掉輸出資料夾裡其他格式的檔案。 |
| 面向 C 第一輪：臺灣 4 個平台與 Penana 的官方資料查核 | `docs/plan-platforms-check.md`、`面向/C_平台供給與制度/C_平台查核表.csv`、`面向/C_平台供給與制度/C_平台查核彙整_v1.docx` | 先寫查核計畫（固定項目、停止規則），再用瀏覽器查 POPO原創、KadoKado、鏡文學、CxC、Penana 的官方頁面；POPO 官網 2026-11-29 顯示系統維護公告無法查核；KadoKado 作者實收 70%、鏡文學提領手續費 7%、CxC 廣告分潤比例未定、Penana Pena 幣 70：30，皆為官方自述；日本、歐美、中國平台未查。 |
| 查核「可能改變計畫」的未知 | `docs/plan-risk-checks.md`、`sources/collection_log.csv` | 依使用者要求先做會改變設計的任務：D 臺灣 4 個平台的營運公司都不在上市、上櫃、興櫃名單（名稱比對），D 的年報資料來源要改；E 以標題搜尋近 12 個月相關討論串遠少於目標，分析單位需定雙層（討論串＋留言）、窗口延長到 2020 年；B 公開說法來源存在但零散。所有「建議改法」尚未動規劃書、大綱、簡報與報告，待使用者確認。 |
| E 目標與 B 完成條件改版、D 與 E 補查 | `docs/plan-risk-checks.md` 第 8 節、規劃書 2.3／2.4／6.1、一頁大綱、`docs/plan-research-flow.md`、`report/04`、`report/07` | E 改為自 2020 年起至少 20 個相關討論串與 300 則留言（原近 12 個月窗口延長，理由只寫在規劃書）；B 改為蒐集到來源用完並標人數；D 以統編比對四份名單與商工登記，六家公司全無公開財報；Dcard 站內搜尋可用，巴哈姆特未查；簡報 E 列因檔案被開啟待改。 |
| D 面向改版與 E 蒐集腳本 | `scripts/collect_ptt.py`、`面向/E_網路討論/E_蒐集進度.md`、規劃書 D 相關段落、一頁大綱 D 列、簡報 PPTX D 與 E 列、`CLAUDE.md`／`AGENTS.md` 第 16 條 | D 資料來源與指標改成商工登記、公開報導、母公司與可比公司集團層級財報（臺灣平台無公開財報）；寫好 PTT 蒐集腳本（search／fetch／build／stats，1.5 秒間隔、誠實 User-Agent、帳號假名化、原始內容只存 data_raw 不進 git、可續跑），並自動寫 manifest、蒐集日誌與進度文件；用 3 篇測試通過；新增「找完資料立刻記錄」規則。簡報 PDF 尚未重產（PyMuPDF 被 Windows 封鎖）。 |
| 消除簡體字 | `report/_quarto.yml`、`report/_language-zh-Hant.yml`、`report/typst-header.typ`、`scripts/check_simplified.py`、`reference/ntu-neg-mac.txt` | Quarto 繁體介面字串覆寫，HTML、DOCX、PDF 輸出掃描皆為 0；NTUSD 兩筆簡體詞改繁體；「嚴禁簡體字」寫入 AGENTS／CLAUDE／HANDOFF |
| 蒐集與統合第一輪（B、C、D、E） | `面向/B_創作者想法/B_創作者公開說法_20261129.csv`、`面向/C_平台供給與制度/C_平台查核表_補充_海外_20261129.csv`、`面向/D_商業環境/D_公開資料彙整_20261129.csv`、`data_processed/ptt_comments.csv`、`面向/E_網路討論/E_蒐集進度.md` | 新增「面向進度總表」；PTT 完整蒐集（176 串、18,456 則）；B 8 位創作者；C 海外 6 平台；D 30 筆公開數據（一手僅閱文）；修 collect_ptt.py 讀候選清單的 BOM 錯誤 |
| A 圖 1、E 編碼與斷詞、B 補查、Dcard | `scripts/a_fig1.py`、`scripts/e_code_first_pass.py`、`scripts/e_segment.py`、`面向/E_網路討論/E_編碼手冊_v0.1.md`、`面向/B_創作者想法/` 新增 3 份 | 圖 1 與 2022 題材表；編碼手冊 v0.1 與 AI 初分；jieba 試跑；B 補到至多 25 筆；Dcard 候選 29 筆 |
| 圖 2、3、4、5 初稿與 Dcard 擴搜 | `scripts/make_figures.py`、`report/figures/fig2–fig5`、`面向/B_創作者想法/B_想法矩陣.csv` | 四張圖初稿（待核對）；Dcard 再讀 3 篇、B 增 5 筆（至多 23）；巴哈姆特試查失敗列入待人工 |
| 資料地圖 | `docs/data-map.md` | 報告各章對應資料檔、欄位、限制與腳本順序；AGENTS／CLAUDE／HANDOFF 加入必讀提示 |
| Quarto 正文初稿與規劃書、一頁大綱同步 | `report/*.qmd`（摘要＋01–10＋附錄）、規劃書附錄 D、一頁大綱 | 全部章節初稿寫成並渲染 HTML；圖 6 以第 8 章表格呈現；建議為「先驗證再投入」＋5 個待驗證假說；規劃書與一頁大綱加入執行現況（簡報已交出，不再同步） |
| E 擴大蒐集 | `scripts/collect_ptt.py`（再搜 5 板 25 關鍵字）、`scripts/e_code_first_pass.py`（核心串 20 類）、Dcard 再讀 5 篇、B 增 2 筆（至多 25） | PTT 增至 222 串／20,910 則；嚴格相關 294 則、23 串、183 人，最大串占 36%；新增「臺灣平台能否吸引中國作者」討論；報告 02、04、07–10、index 同步 |
| Dcard 留言閱讀 | `面向/E_網路討論/E_Dcard留言閱讀紀錄_20261130.csv`、報告第 7 章 | 讀 16 串的可見留言；2020 年後 14 串共約 57 則相關；E 合計約 350 則、36 串（達標待核對）；新增 Dcard 讀者角度小節 |
| 資料地圖檢查與 E 初分第二次判讀 | `scripts/check_data_map.py`、`scripts/e_second_pass_report.py`、`面向/E_網路討論/E_初分第二次判讀結果.md` | 地圖路徑與 CSV 筆數檢查（錯誤 0）；初分抽樣 110 則：Y 同意 87%、引述 5%、原因類別一致 67%、N 無漏標、待核約一半脈絡相關（294 為下限） |
| E 串內脈絡回覆蒐集 | `scripts/e_code_first_pass.py`（新增 context_reply 欄）、`面向/E_網路討論/E_串內脈絡回覆.md`、`data_processed/e_context_replies.csv`（本機） | 使用者決定標準維持嚴格、串內回覆另蒐集：2,680 則、19 串、580 人，抽樣約 63% 脈絡相關；不併入達標統計；嚴格相關仍 294 |
| 待人工處理總清單 | `docs/manual-todo.md`、`面向/E_網路討論/E_Dcard候選清單_20261130.csv`（網址補到 35／41） | 合併 B、C、D、E、A 所有需使用者開啟或判斷的項目（約 30 項，附連結、原因、要做什麼、優先度）；B 舊清單改為指標 |
| 資料地圖自動修正 | `scripts/check_data_map.py --fix` | 筆數不符時自動改成 CSV 實際列數並列出修改（故意改錯一處驗證，修回後與原文一致）；路徑與未登錄檔案仍只報錯 |
| 待人工清單維護機制 | `scripts/check_manual_todo.py`、AGENTS／CLAUDE 第 19 條、`sources/collection_log.csv`（13 列標註已列入清單） | 規則（被擋或待人工必須同 commit 登錄並在日誌下一步標註）；檢查格式、統計待處理（高 6、中 7、低 11）、掃日誌提醒漏登；故意製造漏登與格式錯誤驗證會警告與報錯 |
| 報告結構對照 | `docs/report-structure-review.md` | 讀 syllabus（總整報告占 50%，無格式要求與範例）；對照 CRISP-DM、IMRaD、金字塔原則；列出 5 項待決定的調整建議 |
| 報告結構調整 1、2、3 | `report/01–10`（本章結論）、`report/01-motivation.qmd`（相關研究、成功標準）、`docs/manual-todo.md`（R1） | 每章開頭加「本章結論」；第 1 章新增相關研究與背景（搜尋摘要，待核對）與成功標準表（門檻暫訂）；待人工清單加文獻核對項 |
| C、D 二手數字核對與 Portfolio 評估 | `面向/D_商業環境/D_公開資料彙整_20261129.csv`（新增核對結果欄）、`面向/C_平台供給與制度/C_平台查核表_補充_海外_20261129.csv`、`docs/portfolio-style-review.md` | D：13 列已核對、5 列打不開（KADOKAWA 三列 403、文化部 2016 與 POPO PDF）；閱文非 IFRS 盈利改引新聞稿 8.585 億；鏡文學與 KadoKado 備註更正。C：海外 3 平台 36 列約 25 列一致、9 列更正（カクヨム提領 110 幣、營運公司降為資訊不足、Wattpad 改起價等）。Portfolio 主題與動畫評估（未套用） |
| 奶油色主題與輕度動畫 | `report/custom.scss`、`report/reveal.html`、`report/_quarto.yml`、圖表腳本 | 套用 Portfolio 的奶油底與醒目色、圓角、上浮、進入畫面淡入（含減少動態與列印例外）；圖表底色改奶油色；補回 HTML 的 toc 設定；尚未實際預覽 |
| 報告改為單頁連續捲動（左側目錄跳章） | `scripts/build_single_report.py`、`report/_quarto.yml`（改為 default 專案）、`scripts/render_report.ps1`（先合併、加 -NoClean） | 各章檔合併成 main.qmd，HTML 一頁連續捲動，左側目錄點擊跳章並隨捲動標示；DOCX、PDF 同為單檔；摘要與附錄小節不編號；三種輸出簡體字掃描 0 |
| 修正單頁報告（五項回饋） | `report/single/`（產物）、`scripts/build_single_report.py`、`scripts/render_report.ps1`、`report/custom.scss`、`report/reveal.html`、`report/_quarto.yml` | 左側章節清單恢復（網站側邊欄，點擊跳章並隨捲動標示）；DOCX、PDF 回到原本的 book 格式；淡入改為所有內容物件；表格不再有上浮陰影；提示框改為主題色系；尚未實際預覽 |
