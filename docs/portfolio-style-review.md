# C:\Portfolio 主題與動畫的評估（2026-11-30）

*只做評估，沒有套用到本專案。要不要套、套哪些，由使用者決定。*

## 一、Portfolio 是什麼
Next.js（App Router）＋TypeScript＋Tailwind＋framer-motion＋Lenis（平滑捲動）的個人作品集網站。主題與動畫在 `src/app/globals.css` 與 `src/components/*.tsx`。**本專案是 Quarto 報告（HTML、DOCX、PDF），不是 React 網站，所以 React 元件不能直接搬；只能把「顏色、CSS 轉場、簡單腳本」改寫成 Quarto 能用的 SCSS 與 CSS。**

## 二、主題（顏色）
| 項目 | Portfolio 的值 | 能不能用在 Quarto | 評估 |
|---|---|---|---|
| 淺色底色（暖奶油色） | `--background` #FBF3DC、卡片 #EFE5C8、邊框 #E3D7B5、字色近黑 | 能，直接寫成 Quarto SCSS 變數（`$body-bg`、卡片與表格色） | **適合**。就是你之前說的奶茶色那一類；對比足夠。 |
| 醒目色（標題、連結、按鈕） | `--highlight` #7E6725（對底色 4.92:1，通過 WCAG AA） | 能，用在標題、連結、提示框邊線 | **適合**。深橄欖金，和奶油底同色系，不刺眼。 |
| 深色模式（靛藍） | 背景 #1A09B0、卡片 #3929C2、醒目 #A79EFA | 能（Quarto 內建深淺色切換，需要另一份深色 SCSS） | **不建議照搬**。飽和度很高的藍底，長篇文字閱讀會累；若要深色模式，要另調一組較柔和的深色。 |
| 圓角、陰影（`--radius` 0.625rem、柔和陰影） | 圓角卡片 | 能（CSS） | 適合，提示框與表格可用同樣圓角。 |
| 字型 | Geist（Latin）；中文用系統字 | 中文報告意義不大 | 不需要。 |

## 三、動畫與互動
| 項目 | 做法 | 能不能用在 Quarto | 評估 |
|---|---|---|---|
| 按鈕按下彈跳（tap-bounce，cubic-bezier 過衝） | 純 CSS | 能，但報告裡按鈕很少（複製程式碼、搜尋、目錄切換） | 價值低，可略。 |
| 滑過上浮＋陰影加深（hover lift） | framer-motion `whileHover y:-4` ＋陰影 | 能改成 CSS `transform` 與 `box-shadow` | **適合，輕度**：用在圖片與表格卡片，上浮 2–4px 即可。 |
| 進入畫面淡入（opacity＋位移，約 0.3–0.4 秒） | framer-motion | 能，用 CSS 動畫＋少量 JavaScript（IntersectionObserver） | **可選**：效果柔和、適合「分享發現」的語氣；要加 `prefers-reduced-motion` 關閉，並確保列印與 PDF 不受影響。 |
| 時間軸逐項淡入（stagger） | framer-motion | 本專案沒有時間軸 | 不適用。 |
| 活動分頁指示條的彈簧動畫（site-header） | framer-motion spring | Quarto 目錄的目前章節標示是內建的，可加 CSS 轉場 | 價值低。 |
| Lenis 平滑捲動＋過頂過底彈跳（overscroll-bounce） | JavaScript 接管捲動，並手動做彈跳 | 技術上能，但複雜 | **不建議**。這個元件在 Portfolio 反覆修過（輕滑到頂也會誤彈、觸控板慣性尾巴重複彈跳），接管捲動還可能影響無障礙、錨點跳轉與列印；報告不需要。若只要平滑，用 CSS `scroll-behavior: smooth` 即可。 |
| 圓形選單＋氣泡（深色模式、語言） | React 元件 | 不能搬；Quarto 內建深淺色切換 | 不適用。 |
| 圖片輪播（photo-carousel） | React ＋ AnimatePresence | 報告用不到 | 不適用。 |

## 四、風險與注意
1. **只有 HTML 有效**：DOCX 與 PDF 不會有顏色以外的任何效果；PDF 的顏色要另外設定。
2. **圖表底色**：目前圖是白底。套奶油底後，圖要改成透明底或同色系（只要在 `scripts/make_figures.py` 與 `a_fig1.py` 設 `facecolor`）。
3. **對比度**：奶油底配深色字沒問題；淺灰註解字、細框線要檢查，確保 WCAG AA。
4. **動畫要克制**：只留短而柔和的淡入與上浮；一律支援 `prefers-reduced-motion`；列印、PDF 不載入。
5. **重現性**：自訂樣式放在 `report/custom.scss`（與一小段 CSS／JS）並進 git，別人用 `quarto render` 就能得到同樣外觀，不依賴 Node 或 npm。

## 五、建議套用的組合（待使用者決定）
1. **一定值得**：奶油淺色底、醒目色標題與連結、柔和圓角的提示框與表格（純 SCSS，風險最低）。
2. **可以加**：圖片與表格的輕度上浮效果；進入畫面淡入（含 reduced-motion）。
3. **不要套**：Lenis 平滑捲動與過頂彈跳、React 的選單與輪播、靛藍深色模式（若要深色，另調柔和版）。
4. 套用時一併把圖改成配合奶油底的顏色，再渲染 HTML 給使用者預覽。

## 六、套用紀錄（2026-11-30，使用者決定）
- **已套用**：奶油淺色底與醒目色標題連結、圓角提示框與表格（`report/custom.scss`）；圖片、表格、提示框的滑過輕度上浮；標題、圖片、表格、提示框進入畫面時短暫淡入（`report/reveal.html`，支援「減少動態效果」、列印不動作）；圖表底色改為奶油色（`scripts/make_figures.py`、`scripts/a_fig1.py`）。
- **對比度（計算值）**：正文對底 15.36、醒目色對底 4.92、說明字對底 6.59；醒目色標題放在卡片底色上為 4.34（標題字級大，達 WCAG AA 大字標準 3:1；一般字級連結請避免放在卡片底色上）。
- **未驗證**：因無法在預覽窗開啟本機伺服器，沒有看到實際畫面；請使用者開啟 `report/_output/index.html` 預覽並回報。
- **列為不一定要做的待辦**：Lenis 式平滑捲動與過頂彈跳（技術上可試，風險見第三節）。
