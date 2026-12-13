# 資料地圖：報告每一章從哪裡抓資料

*建立：2026-11-30。寫報告前先看這份；每次新增或搬移資料檔，同一個 commit 更新這裡。*

## 給其他 AI 的用法
1. 要寫某一章或畫某張圖，先到「二、逐章對照」找該章那一列，只開那一列列出的檔案。
2. 引用任何數字前，讀同一列的「欄位與口徑」和「限制與缺口」，並在報告裡一併寫出限制（分母、未加權、一手或二手、待核對）。
3. 找不到檔案或與地圖不符：以實際檔案為準，修正地圖，並在 `sources/collection_log.csv` 記一列。
4. 資料有缺口時不要自己補或推估；寫成「資訊不足」，並把缺口列進 `實作進度.md` 待辦。
5. 專案規則見 `AGENTS.md`（Codex）或 `CLAUDE.md`（Claude），進度見 `實作進度.md`。不要用簡體字，產出後執行 `python scripts/check_simplified.py`。

路徑都相對於專案根目錄。標「不進 git」的檔案只在本機（`.gitignore` 排除），換電腦要重新跑腳本或重新取得。

## 一、層次與總索引
| 層 | 位置 | 內容 |
|---|---|---|
| 原始資料 | `data_raw/`（不進 git，只有 README 與 `manifest.csv` 進 git） | 官方調查原檔、PTT 原始 JSON；Dcard 只存說明（`data_raw/dcard/README.txt`），原文未另存 |
| 處理後資料 | `data_processed/`（不進 git） | 指標表、PTT 整理留言表、AI 初分、斷詞抽樣 |
| 面向成果 | `面向/A…E/`（進 git） | 各面向的整理表、彙整與進度說明；**報告引用的主要來源** |
| 來源與日誌 | `sources/source_register.csv`、`sources/collection_log.csv`、`sources/leads.md`、`data_raw/manifest.csv` | 資料集登錄、每次蒐集的日誌（做了什麼、回答與沒回答什麼）、檔案清單 |
| 腳本 | `scripts/` | 可重現的程式（見第四節） |
| 圖 | `report/figures/fig1_readers.png`、`fig2_creators.png`、`fig3_platforms.png`、`fig4_business.png`、`fig5_trend.png`、`fig6_discussion.png`、`fig7_wordfreq.png`、`fig8_keyness.png`（強制加入 git） | 圖 1–8（圖 4 為流程圖）；證據對照表在第 8 章以表格呈現，沒有圖號 |
| 報告原稿 | `report/index.qmd`、`01-motivation.qmd`、`02-data-methods.qmd`、`03-readers.qmd`、`04-creators.qmd`、`05-platforms.qmd`、`06-business.qmd`、`07-discussion.qmd`、`08-integration.qmd`、`09-recommendation.qmd`、`10-limits.qmd`、`appendix.qmd`；網頁圖示 `favicon.png`（來自使用者的 orange-sheep）；設定 `_quarto.yml`、`_language-zh-Hant.yml`、`typst-header.typ`；外觀 `custom.scss`（奶油色主題）、`reveal.html`（輕度動畫腳本） | Quarto 初稿；數字以各面向成果為準 |
| 待人工清單 | `docs/manual-todo.md`（舊的 `面向/B_創作者想法/B_待人工開啟清單.md` 只剩指標） | 所有需要使用者開啟、貼內容或判斷的項目（B、C、D、E、A） |
| 計畫文件 | `docs/plan-research-flow.md`、`docs/plan-quarto-report.md`、`docs/plan-platforms-check.md`、`docs/plan-risk-checks.md`、`docs/report-structure-review.md`（報告結構與常見寫法對照）、`docs/portfolio-style-review.md`（Portfolio 主題與動畫的評估，未套用）；`docs/archive-done.ps1`（進度表歸檔） | 研究流程、報告大綱、平台查核計畫、風險與補查結果 |
| 進度與規則 | `實作進度.md`、`docs/plan-*.md`、`AGENTS.md` | 狀態、計畫與規則 |

## 二、逐章對照
| 章 | 要回答 | 資料檔（主要） | 欄位與口徑 | 限制與缺口（寫報告必須提） |
|---|---|---|---|---|
| 摘要、01 動機 | 為什麼做、研究問題 | `docs/plan-research-flow.md`、規劃書 DOCX | 一條主線與五面向 | 「機會」是待驗證假說 |
| 02 資料與方法 | 資料來源、方法、查核四態 | `sources/source_register.csv`、`sources/collection_log.csv`、`data_raw/manifest.csv`、`docs/plan-risk-checks.md` | 四態：已確認提供／已確認未提供／資訊不足／不適用 | 各面向限制見下；E 的原文不再散布 |
| 03 讀者（A） | 讀者想看什麼、怎麼看臺灣作者、付費 | `data_processed/A_indicators.csv`（16 列：人數、分母、比例）；`面向/A_讀者偏好與消費/A_2022_題材表.csv`（22 列）；`A_初步結果_20261125.md`；圖 1 `report/figures/fig1_readers.png` | 2025 調查 n=2,000、未加權；2022 報告小說／網路小說讀者 N=894、前 10 題材 | **兩次調查不能合併**；「文學圖書」不等於網路小說；2025 分不出臺灣原創網路小說，只能用平台使用率代理（POPO 8.4%、鏡文學 12.5%、CxC 4.0%，分母電子圖書讀者 694）；2022 第二組題材未抄 |
| 04 創作者（B） | 在不在意沒有平台、選平台原因、困難收益 | `面向/B_創作者想法/`：`B_創作者公開說法_20261129.csv`（8 列）、`B_PTT創作者發言_20261130.csv`（4 列）、`B_Dcard創作者發言_20261130.csv`（10 列）、`B_補查_作者自述文章_20261130.csv`（3 列）、`B_想法矩陣.csv`（29 列；圖 2 資料，初判）、`B_人工補充_20261130.csv`（14 列；使用者提供的巴哈、天下與 Penana 系列，H8–H14 為鬱兔章節，H11 僅見開頭）；使用者存檔的 5 個檔案（`人工核對資料/`）已登記於 `data_raw/manifest.csv`；圖 2 | 每筆含身份依據、涉及平台、對應問題、改述、自述數字、信心 | **B1 沒有任何人明確表達**（維持原 B1，結論寫「未見」＋來源偏誤）；累計至多 25 筆、跨來源可能同一人；稿酬數字只有零星自述；Dcard、巴哈創作區部分被擋，見 `docs/manual-todo.md` |
| 05 平台（C） | 各平台功能、制度、營運 | `面向/C_平台供給與制度/C_平台查核表.csv`（臺灣 4 平台＋Penana，88 列）、`C_平台查核表_補充_海外_20261129.csv`（9 平台，153 列）、`C_平台查核彙整_v1.docx`；圖 3 | 17 個固定項目，四態＋說明＋網址＋查核日 | POPO 官網維護中（資訊不足）；海外平台 36 列已於 2026-11-30 核對原頁（約 25 列一致、9 列已更正、1 列打不開，「核對結果」欄有記錄；カクヨム營運公司降為資訊不足）；Royal Road、Webnovel／起點、晉江被擋，灰色＝資訊不足，不可寫成未提供；6 個海外平台皆未公開分潤百分比 |
| 06 商業（D） | 收入、分潤、市場規模、營運公司 | `面向/D_商業環境/D_市場規模推估_20261130.csv`、`D_市場規模推估_20261130.md`（TAM、SAM、SOM 自建推估；每個參數標確切、推估、假設）、`D_公開資料彙整_20261129.csv`（38 列；含 TOM 年報、文化部 2024 調查）；原檔 `data_raw/moc/`；營運公司商工登記與名單比對見 `docs/plan-risk-checks.md` 第 8 節；圖 4 | 每列標一手或二手、年度、來源網址 | **2026-11-30 已逐列核對原頁：13 列已核對（含閱文 3 列一手、非 IFRS 盈利改引新聞稿），5 列打不開（KADOKAWA 三列 403、文化部 2016 PDF、POPO PDF），仍須人工**；表中「核對結果」欄記錄每列狀態；臺灣網路小說專項市場規模查無；POPO 的 70/30 仍是搜尋摘要未核實；KadoKado 實收銷售額 70％與 Penana 70：30（文件標示 2 年前更新）已在 C 表由官方頁面確認；臺灣 4 平台營運公司均無公開財報；不推估營收獲利 |
| 07 網路討論（E） | 讀者與創作者怎麼談、為何不看 | `data_processed/ptt_comments.csv`（56,479 列＝則，帳號假名）、`e_coding_firstpass.csv`（AI 初分）；`面向/E_網路討論/E_編碼手冊_v0.1.md`、`E_編碼初分結果.md`、`E_初分第二次判讀結果.md`、`E_串內脈絡回覆.md`（另蒐集的串內回覆約 3,500 則，不計入嚴格相關；逐則表 `data_processed/e_context_replies.csv` 本機）（抽樣 110 則：初分 Y 約 87% 同意，原因類別一致約 67%）、`E_可行性查核_20261125.md`、`E_文字分析結果.md`（詞頻、關鍵詞、主題指標；斷詞用 `reference/custom_dict.txt` 與 `data_raw/jieba/dict.txt.big`）、`E_巴哈姆特閱讀紀錄_20261130.csv`（6 列）、`E_對臺灣平台的態度_20261130.md`（105 則提到平台的留言的態度推估）、`E_蒐集進度.md`、`E_Dcard候選清單_20261130.csv`（49 列）、`E_Dcard留言閱讀紀錄_20261130.csv`（18 列；已讀 18 串的留言與判斷）、`E_留言彙整_v1.docx`（改述）；圖 5 | 留言為記錄單位、討論串為情境單位；主題 9 類、原因類別 R1–R8 | **相關留言標準維持嚴格（使用者 2026-11-30 決定），串內脈絡回覆另蒐集、不併入統計**；PTT 嚴格相關 340 則、35 串、213 人，最大串占 31%（AI 初分）；加 Dcard 人工閱讀約 64 則，合計約 400 則、近 50 串，達原訂目標但待人工核對**；初分未經人工核對、引述未去除；只有 PTT（5 板）＋少量 Dcard；巴哈姆特未查；原文不公開散布，報告只放改述與短引述（15 字內） |
| 08 整合 | 需求是否被平台回應 | `report/08-integration.qmd`（證據對照表以表格呈現）；各面向成果；`面向/整合比對/README.md`（空） | 每列：需求、證據（來源面向）、平台是否回應、證據強度 | 回應判斷是研究者初判；核心疑問 1、2 與市場規模證據不足；機會與挑戰都是待驗證假說 |
| 09 建議、10 限制 | 要不要做、怎麼做；不能說什麼 | `report/09-recommendation.qmd`、`report/10-limits.qmd`、`docs/plan-risk-checks.md` | 建議為「先驗證再投入」＋待驗證假說 H1–H5 | 見各列限制欄 |
| 附錄 | 來源與重現說明 | `sources/`、`scripts/`、`reference/`、`report/_quarto.yml` | | |

## 三、參考資料
`reference/`：`stop_words.txt`（含否定與轉折詞，使用前須先移除）、`ntu-pos-mac.txt`、`ntu-neg-mac.txt`（NTUSD，涵蓋不足）、README。

## 四、腳本與可重現順序
| 腳本 | 輸入 → 輸出 |
|---|---|
| `scripts/extract_codebook.py` | 2025 調查 xlsx → `data_processed/A_candidate_variables.csv` |
| `scripts/a_indicators.py` | xlsx → `data_processed/A_indicators.csv` |
| `scripts/a_fig1.py` | A_indicators.csv ＋ 2022 題材（程式內，由研究者讀頁面圖抄錄，共 22 項）→ 圖 1、`A_類型化指數_20261130.csv`（自訂題材類型化程度）、`A_2022_題材表.csv` |
| `scripts/collect_ptt.py` search／fetch／build／stats | PTT → `data_raw/ptt/`、`data_processed/ptt_comments.csv`、`面向/E_網路討論/E_蒐集進度.md`；自動寫 manifest 與日誌 |
| `scripts/e_code_first_pass.py` | ptt_comments.csv → `e_coding_firstpass.csv`、`E_編碼初分結果.md` |
| `scripts/e_second_pass_report.py` | 初分抽樣 110 則的獨立第二次判讀（判讀記在腳本內）→ `data_processed/e_second_pass_sample.csv`、`E_初分第二次判讀結果.md`、`E_串內脈絡回覆.md`（另蒐集的串內回覆約 3,500 則，不計入嚴格相關；逐則表 `data_processed/e_context_replies.csv` 本機） |
| `scripts/e_text_analysis.py` | 斷詞、詞頻、關鍵詞比較（G²）與主題指標 → `data_processed/e_wordfreq_relevant.csv`、`e_keyness.csv`、`e_indicators.csv`、`e_tfidf_threads.csv`、`e_bigram.csv`、`e_tokens_sample.csv`、`面向/E_網路討論/E_文字分析結果.md`、`report/figures/fig5_trend.png`、`fig7_wordfreq.png`、`fig8_keyness.png`、`fig9_tfidf.png`、`fig10_bigram.png` |
| `scripts/make_figures.py` | B、C CSV 與初分 → 圖 2–5、`B_想法矩陣.csv` |
| `scripts/build_single_report.py` | 把 `report/` 的各章 .qmd 合併成 `report/main.qmd`，並產生 `report/_quarto.yml`（Quarto website 專案，單頁連續捲動；外觀仿 book：左側可展開的章節與小節清單點擊跳轉、右側本頁目錄、固定在畫面底部的章節橫幅（上一章、目前章節、下一章）；Quarto 內建搜尋在直接開檔案時不能用，改由 `report/reveal.html` 提供離線搜尋）。各章檔才是內容來源；main.qmd 是產物、不進 git |
| `scripts/render_report.ps1` | 先合併再渲染；輸出在 report/_output 的 index.html（專案位置不變）。DOCX、PDF 目前不輸出（待辦：最後一次輸出），需要時用 `-To docx` 或 `-To typst` |
| `scripts/check_simplified.py` | 掃專案與輸出的簡體字，要求總計 0 |
| `scripts/fig_style.py` | 圖 1、2、3、5 共用的 plotnine（ggplot2 語法）樣式：白底、theme_classic、主色深藍；需 `pip install plotnine`（0.15.9）；圖 4 仍用 matplotlib 畫方塊流程圖 |
| `docs/heading-review.md` | 報告小標題檢視：過於白話的標題與建議改法（待使用者確認後才改報告） |
| `docs/course-notes.md` | 課堂內容紀錄（syllabus、各週單元、與專案的對應、閱讀完成度；新課程內容出現時更新） |
| `scripts/d_market_estimate.py` | 市場規模推估（TAM、SAM、SOM，低中高情境與敏感度）→ `面向/D_商業環境/D_市場規模推估_20261130.csv`、`面向/D_商業環境/D_市場規模推估_20261130.md`、`report/figures/fig11_market.png` |
| `scripts/e_platform_stance.py` | 提到平台的 105 則留言的態度歸類（AI 判讀）→ `面向/E_網路討論/E_對臺灣平台的態度_20261130.md`、`report/figures/fig12_stance.png` |
| `scripts/a_genre_index.py` | 題材類型化程度（網路小說與文學的操作型區別）→ `面向/A_讀者偏好與消費/A_類型化指數_20261130.csv` |
| `scripts/d_sequential_tree.py` | 多階段決策樹（五種策略、三種團隊規模、8 個情境、最大後悔值；第 9 章最終建議的依據）→ `面向/D_商業環境/D_多階段決策樹_20261213.csv`、`面向/D_商業環境/D_多階段決策樹_20261213.md`、`report/figures/pro_seqtree.png`、`簡報/figs/seqtree.png` |
| `scripts/build_ppt_three43.py` | 三面向簡報 v4.3（沿用 v4.2 前 4 頁，加決策推導與建議兩頁）→ `簡報/三面向_v4.3.pptx` |
| `scripts/d_decision_analysis.py` | 決策分析（損益兩平、決策樹與 EVPI、敏感度）→ `面向/D_商業環境/D_決策分析_20261130.csv`、`面向/D_商業環境/D_決策分析_20261130.md`、`report/figures/fig13_breakeven.png` |
| `scripts/a_logit.py` | 邏輯迴歸（誰是小說平台使用者與付費者；numpy IRLS）→ `面向/A_讀者偏好與消費/A_邏輯迴歸_20261130.csv`、`面向/A_讀者偏好與消費/A_邏輯迴歸_20261130.md` |
| `scripts/d_cost_bottom_up.py` | 固定成本由下而上推估（薪資來源 `data_raw/mol/`，本機）→ `面向/D_商業環境/D_成本由下而上_20261201.csv`、`面向/D_商業環境/D_成本由下而上_20261201.md` |
| `scripts/e_topic_sentiment.py` | NMF 主題、詞典法情緒、詞共現、熵新詞（探索）→ `data_processed/e_topics_nmf.csv`、`e_sentiment_by_topic.csv`、`e_cooccurrence.csv`、`e_newwords.csv`、`面向/E_網路討論/E_主題與情緒補充_20261201.md` |
| `scripts/report_figs_pro.py` | 報告用分析圖（plotnine）→ `report/figures/pro_*.png` |
| `scripts/build_ppt_faces.py` | 五面向結構簡報與講稿 → `簡報/期末上台簡報_v0.9.pptx`、`簡報/講稿大綱.md` |
| `scripts/build_ppt_story.py` | 有主線的簡報與講稿 → `簡報/期末上台簡報_v0.8.pptx`、`簡報/講稿大綱.md` |
| `scripts/build_ppt_report_figs.py` | 以報告原圖組成的參考簡報 → `簡報/期末上台簡報_v0.7.pptx` |
| `scripts/build_ppt_v3.py` | 以分析圖為主的簡報 → `簡報/期末上台簡報_v0.4.pptx` |
| `scripts/build_oral_ppt.py` | 期末上台簡報（5 分鐘）→ `簡報/期末上台簡報_v0.2.pptx` |
| `scripts/d_gates.py` | 關卡門檻倒推與文獻查證程度 → `面向/D_商業環境/D_關卡門檻倒推_20261203.md` |
| `面向/D_商業環境/D_參數查證_20261207.md` | 假設參數的外部數字查證（校正係數、取得比例、編制），尚未寫進模型 |
| `scripts/d_monte_carlo.py` | 蒙地卡羅模擬（SAM、SOM、損益兩平機率、EVPI，四種假設變體）→ `面向/D_商業環境/D_蒙地卡羅_20261130.csv`、`面向/D_商業環境/D_蒙地卡羅_20261130.md`、`report/figures/fig14_montecarlo.png` |
| `docs/course-usage-log.md` | 報告使用的課堂內容紀錄（用了什麼、怎麼用、刻意不用的理由） |
| `docs/decision-tools.md` | 決策工具清單（策略管理與作業管理的資料型決策工具、來源、與本專案的對應） |
| `scripts/make_manual_checklist.py` | 由 `docs/manual-todo.md` 的待處理項目自動產生 Word 檢核清單 → `人工核對資料/人工核對清單_第<版本>版.docx`（本機，不進 git） |
| `scripts/check_report_numbers.py` | 核對報告關鍵數字（嚴格相關、串數、發言者、最大串占比、創作者人數、PTT 總則數）與資料檔一致，並找已知過時字串 |
| `scripts/check_ai_patterns.py` | 掃 report/*.qmd 的 AI 寫作痕跡用語與句型（清單與處理紀錄見 `docs/ai-writing-patterns.md`），只提示、不改檔 |
| `scripts/check_manual_todo.py` | 檢查待人工清單格式、列出待處理數量，並掃蒐集日誌提醒尚未登錄到清單的被擋項目 |
| `scripts/check_data_map.py` | 檢查本文件的路徑與 CSV 筆數是否與實際一致；`--fix` 自動修正筆數 |

## 五、維護與檢查
- 執行 `python scripts/check_data_map.py`（加 `--fix` 會自動把筆數改成實際列數並列出每一處修改；只修這一種數字）：檢查本文件列出的路徑是否存在、`檔名（N 列）` 的筆數是否等於 CSV 實際列數，並列出尚未被本文件提到的檔案。**寫法規定**：CSV 的筆數一律寫成 `` `檔名.csv`（N 列） ``，檢查腳本才讀得到。
- 每次新增、搬移、改名資料檔，或資料筆數改變，在同一個 commit 更新本文件並執行檢查腳本。

## 六、已知問題與使用規則
- 引用數字前確認「分母」與「未加權」；網路討論只能寫「在選定場域的討論中」。
- 子代理蒐集的 C 補充、D、B 補查資料多為搜尋摘要，標「待核對」者在報告中須先人工開原頁再引用。
- 被擋的頁面、需人工處理的 PDF 與需你判斷的項目，**全部集中在 `docs/manual-todo.md`**（附完整連結、原因、要做什麼、優先度、狀態）；新發現的一律補在那裡（規則見 AGENTS.md／CLAUDE.md 第 19 條，由 `scripts/check_manual_todo.py` 檢查）。
- 帳號只用 HMAC 假名；原始 PTT／Dcard 文字不進 git、不放報告。
