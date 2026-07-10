# OzonMonitorDashboard 專案說明書

**版本**：v1.0
**日期**：2026-07-07
**用途**：Phase 1 驗證 — 48 小時內用真實數據拿到「有人願意付費」的信號

---

## 一、專案是什麼

**目標**：做一個給中國 Ozon 卖家用的競品監控 Dashboard（中文介面 + 微信警報 + 按月費訂閱）。

**商業邏輯**：大量潮汕/揭陽卖家正在進入俄羅斯 Ozon 平台賣不鏽鋼盆、五金等輕工貨，但他們最缺的是：**實時競品監控 + 數據驅動決策**。我們不做淘金者，我們做「賣鏟子的人」。

**核心功能**：
- ✅ 自動追蹤 SKU 價格、評價數量
- ✅ 評價增速計算（銷量 proxy）
- ✅ 價格變動 ±5% 以上即時微信推送
- ✅ 熱門尺寸/類目趨勢分析

**當前階段**：Phase 1 需求驗證（不做產品，先驗證有人願意付錢）

---

## 二、檔案架構總覽

```
E:\OzonMonitorDashboard\
│
├── 📄 說明書（你現在看的這個）
├── 📄 README.md                  ← 快速總覽
├── 📄 執行計劃.md                 ← 完整商業計劃
│
├── 📁 docs/                      ← 所有文件
│   ├── phase1-report-template.md   ← PDF 報告模板（直接套用）
│   ├── phase1-community-messaging.md ← 社群話術（複製即用）
│   ├── market-ninja-guide.md       ← Market Ninja 5分鐘上手
│   └── carrd-landing-page-copy.md  ← Landing Page 文案（複製即用）
│
├── 📁 data/                      ← 數據（你自己填）
│   └── data-collection-template.csv ← 每天抓完數據後填這裡
│
├── 📁 src/                       ← Python 程式碼
│   ├── analyze.py                 ← 原始版分析腳本
│   └── process_ozon_data_v2.py    ← 增強版（推薦用這個）
│
├── 📁 output/                    ← 腳本輸出（自動生成）
│   ├── price_trend.png           ← 價格走勢圖
│   ├── review_growth.png         ← 評價增速圖
│   └── report_simple_*.txt       ← 簡潔文字報告
│
├── 📁 sql/                       ← 數據庫（Phase 2 用）
│   └── schema.sql                ← PostgreSQL 數據模型
│
├── 📄 requirements.txt           ← Python 依賴
├── 📄 run.bat                    ← Windows 雙擊啟動
└── 📄 run.ps1                   ← PowerShell 啟動
```

---

## 三、安裝與環境準備（10 分鐘完成）

### 3.1 安裝 Python

1. 訪問 [python.org/downloads](https://www.python.org/downloads/)
2. 下載 Python 3.8 或更高版本
3. 安裝時**務必勾選**「Add Python to PATH」
4. 開啟終端，輸入確認：
```bash
python --version
# 應該顯示 Python 3.x.x
```

### 3.2 安裝 Market Ninja 擴充套件

1. 打開 Chrome 或 Edge
2. 訪問 Chrome Web Store
3. 搜尋「Ozon price tracker」或「Market Ninja」
4. 安裝並登入（如需要）

**替代方案**：用 WebScraper.io（免費 Chrome 擴充套件）

### 3.3 安裝依賴套件

**方式一：雙擊自動安裝（推薦）**
```bash
# 在專案資料夾內雙擊 run.bat
```

**方式二：手動安裝**
```bash
cd E:\OzonMonitorDashboard
pip install -r requirements.txt
```

### 3.4 驗證環境

```bash
python -c "import pandas, matplotlib; print('✅ 環境正常')"
```

---

## 四、日常使用流程（每天 30 分鐘）

### 每日工作流

```
┌─────────────────────────────────────────────┐
│  Day 1-5：每日重複（收集數據）              │
│                                             │
│  1. 打開 Ozon，搜尋 8 個目標 SKU            │
│  2. 用 Market Ninja 抓取數據               │
│  3. 填入 data-collection-template.csv      │
│  4. 存檔離開                                 │
└─────────────────────────────────────────────┘
                  ↓（第 3-5 天後）
┌─────────────────────────────────────────────┐
│  Day 6：生成報告                             │
│                                             │
│  1. 雙擊 run.bat                            │
│  2. 選擇 [2] 增強版 v2 --simple            │
│  3. 查看 output/ 裡的圖表和報告             │
│  4. 用報告內容填充 PDF 模板                  │
│  5. 發到微信群測試反應                      │
└─────────────────────────────────────────────┘
```

### 4.1 抓數據（每天 20 分鐘）

**Step 1**：在 Ozon 搜尋以下關鍵詞：
```
кухонная мойка нержавеющая сталь 60x45
кухонная мойка нержавеющая сталь 50x50
кухонная мойка нержавеющая сталь 60x50
мойка из нержавеющей стали Gerhome 60x45
кухонная мойка нержавеющая сталь 50x45
мойка нержавейка с PVD покрытием
двойная мойка нержавеющая сталь 60x45
кухонная мойка 70x50 нержавеющая
```

**Step 2**：每個關鍵詞選 1 個熱門商品（共 8 個）
挑選標準：
- ✅ 評價數 ≥ 300（說明有穩定銷量）
- ✅ 有「有貨」標示
- ✅ 不同尺寸（增加報告多樣性）

**Step 3**：用 Market Ninja 抓取每個商品
- 點擊擴充套件圖標 → 自動顯示：當前價格、原價、評價數、賣家數
- 記錄到 CSV 或直接複製

**Step 4**：填入數據模板
打開 `data/data-collection-template.csv`，對應欄位填入：
```
日期, SKU_ID, 商品名稱, 尺寸, 價格, 原價, 折扣%, 評價數, 評分, 賣家數, 是否有貨
```

**Step 5**：每天同一時間重複（建議晚上 8-10 點）
連續抓 **3-5 天** 後數據就有趨勢了。

### 4.2 生成報告（1 分鐘）

**方式一：雙擊 run.bat 選擇模式**

```
OzonMonitor 快速啟動
=======================================
[1] 原始版 analyze.py（完整模式）
[2] 增強版 v2 --simple（簡潔模式，推薦）
[3] 增強版 v2 完整模式
[4] 安裝依賴套件
[5] 退出
請選擇：
```

**方式二：直接命令列**
```bash
# 簡潔模式（推薦 Phase 1 用）
python src/process_ozon_data_v2.py --csv ozon_data.csv --simple

# 完整模式
python src/process_ozon_data_v2.py --csv ozon_data.csv
```

**輸出文件**：
- `output/price_trend.png` — 價格走勢折線圖
- `output/review_growth.png` — 評價增速圖
- `docs/reports/report_simple_*.txt` — 簡潔文字報告

### 4.3 製作 PDF 報告（10 分鐘）

1. 打開 [Canva.com](https://www.canva.com)（免費）
2. 搜尋「Business Report」模板
3. 把 `output/` 裡的圖表和文字報告內容填入
4. 按照 `docs/phase1-report-template.md` 的結構排列
5. 匯出 PDF

**PDF 應包含**：
- 封面（標題 + 日期）
- 執行摘要（3 個關鍵發現）
- 價格走勢圖
- 評價增速排行
- 市場洞察與建議
- 行動呼籲（引導加入內測）

### 4.4 發群測試（今天就能做）

用 `docs/phase1-community-messaging.md` 的話術：

**微信群版本（首選）**：
```
大家好，我這兩週監控了不鏽鋼盆類目幾個熱門尺寸的競品情況，
做了一份簡單的監控報告，包含價格走勢、評價增速、主要競爭者分析。
有興趣的可以回「1」或私信我領取 🙌

另外我正在開發一個自動化 Dashboard（價格警報 + 評價追蹤 + 微信推送），
如果你們也在 Ozon 賣這個類目，歡迎一起聊聊需求。
```

**雨果論壇版本**：
用 `docs/carrd-landing-page-copy.md` 的 Hero + Benefits 內容，直接發帖。

---

## 五、腳本使用說明

### 5.1 process_ozon_data_v2.py（增強版 v2）

**功能**：
- 讀取 CSV → 計算價格變化 → 計算評價增速 → 生成圖表 + 文字報告
- 支援 `--simple` 簡潔模式
- 支援 Google Sheets（需 creds.json）

**參數**：
| 參數 | 說明 |
|---|---|
| `--csv 檔名.csv` | 從 data/ 目錄讀取指定 CSV |
| `--simple` | 簡潔模式，只輸出文字報告（推薦） |
| `--use-sheets` | 從 Google Sheets 讀取（需 creds.json） |
| `--sheet-id ID` | Google Sheets 的文件 ID |

**使用範例**：
```bash
# 最常用：簡潔報告
python src/process_ozon_data_v2.py --csv ozon_data.csv --simple

# 完整報告 + 圖表
python src/process_ozon_data_v2.py --csv ozon_data.csv
```

**輸出範例（--simple 模式）**：
```
=== Ozon 簡潔競品監控報告 ===
生成時間：2026-07-07 17:00
監控 SKU 數：8

【價格波動最大 Top 5】
  60x45cm 雙槽水槽          ↑ 8.2%
  50x50cm 單槽             ↓ 5.1%

【評價增速 Top 5】
  60x45cm 雙槽水槽          +15.3%
  50x40cm 單槽             +9.8%
```

### 5.2 analyze.py（原始版）

功能與 v2 相同但輸出更詳細，適合：
- 需要導出 processed_data.csv
- 需要完整 Markdown 格式報告
- Phase 2 開發時參考邏輯

```bash
python src/analyze.py
```

### 5.3 數據格式說明

**輸入 CSV 必填欄位**：
| 欄位名 | 說明 | 範例 |
|---|---|---|
| date | 日期（YYYY-MM-DD） | 2026-07-08 |
| sku_id | 商品 ID | 123456789 |
| sku_name | 商品名稱 | 雙槽不鏽鋼水槽 60x45cm |
| price_rub | 當前價格（₽） | 2150 |
| original_price_rub | 原價（₽） | 2500 |
| review_count | 評價數 | 892 |

**選填欄位**：
| 欄位名 | 說明 |
|---|---|
| size | 尺寸規格 |
| rating | 評分（1.0-5.0） |
| seller_count | 賣家數 |
| in_stock | 是否在售（true/false） |
| notes | 備註 |

---

## 六、疑難排解

### 常見問題

**Q：執行腳本報錯「找不到模組」**
```
A：pip install -r requirements.txt
```

**Q：圖表中文顯示為方塊**
```
A：確保系統已安裝中文字體（Microsoft YaHei / SimHei）
   或修改 src/process_ozon_data_v2.py 裡的字體設定
```

**Q：Market Ninja 抓不到數據**
```
A：嘗試用 WebScraper.io 替代，或直接手動記錄到 CSV
```

**Q：CSV 格式錯誤**
```
A：確保使用英文逗號「,」分隔，不使用中文頓號
   日期格式為 YYYY-MM-DD
   數值欄位不包含 ₽ 或其他符號
```

**Q：Python 版本不相容**
```
A：需要 Python 3.8 或更高版本
   下載：https://www.python.org/downloads/
```

### 錯誤訊息對照

| 錯誤訊息 | 解決方案 |
|---|---|
| `ModuleNotFoundError: No module named 'pandas'` | 執行 `pip install pandas matplotlib` |
| `FileNotFoundError: ozon_data.csv` | 確認 CSV 檔案在 `data/` 目錄 |
| `UnicodeEncodeError` | 腳本已設定 UTF-8，如仍報錯，終端執行 `chcp 65001` |

---

## 七、數據模板使用說明

### 7.1 每日記錄流程

```
Day 1（今天）：抓取 8 個 SKU 的第一天數據
   ↓
Day 2-5：每天同一時間重複
   ↓
Day 6：執行腳本生成報告
   ↓
之後：每週更新一次數據
```

### 7.2 Google Sheets 替代方案（可選）

如果不想每次手動填 CSV：
1. 建立 Google Sheets
2. 命名分頁：07-08、07-09、07-10...
3. 每個分頁結構與 CSV 相同
4. 使用 `--use-sheets --sheet-id YOUR_ID` 參數直接讀取

需要先建立 `creds.json`（Google Cloud Service Account 憑證）

### 7.3 數據備份

建議每週將 `data/` 資料夾備份到雲端（OneDrive / Google Drive），防止數據丢失。

---

## 八、Landing Page 搭建（可選）

當有 3-5 個用戶表示感興趣後，建議搭建 Landing Page 收集名單。

**使用 Carrd（推薦，免費且快速）**：
1. 訪問 [carrd.co](https://carrd.co)
2. 免費建立一個頁面
3. 直接複製 `docs/carrd-landing-page-copy.md` 的文案貼入
4. 加入你的微信二維碼
5. 發佈並收集 email / 微信

---

## 九、Phase 1 驗證成功標準

| 指標 | 目標 | 說明 |
|---|---|---|
| 社群互動率 | 15 人以上主動互動 | 回「1」、要報告、問問題 |
| 付費意願 | 至少 5 人明確說願意付費 | 199-399 RMB/月 |
| 痛點確認 | 「價格監控」被提及 ≥5 次 | 確認是核心痛點 |
| 下一步意願 | 至少 3 人主動問什麼時候能用 | 最強 buying signal |

**未達標怎麼辦**：
- 如果少於 5 人願意付費 → 轉方向：做「付費競品分析報告服務」（每份 99-299 RMB，更輕更快回現）

---

## 十、Phase 2 預備（驗證通過後）

驗證通過後，Phase 2 將開始 MVP 開發：

**技術架構**：
```
數據源
  ├─ Ozon Seller API（自家數據）
  ├─ 商業 API（萌啦OZON數據 或 ScrapeIt）
  └─ 每日 Cron Job → PostgreSQL

後端：FastAPI + PostgreSQL + Redis
前端：Streamlit（MVP）/ React（正式版）
警報：Server 醬 / 企業微信 API
部署：騰訊雲 / 阿里雲 VPS
```

**Phase 2 交付物**：
- 完整的 Web Dashboard（中文介面）
- 微信警報推送功能
- 用戶訂閱系統（Freemium + 收費）
- 正式定價上線

詳細計劃見：[charlie-munger-sell-shovels-curried-cocke.md](charlie-munger-sell-shovels-curried-cocke.md)

---

## 十一、檔案索引

| 檔案 | 你需要做的動作 |
|---|---|
| `docs/phase1-report-template.md` | 閱讀 → 按結構用 Canva 做 PDF |
| `docs/phase1-community-messaging.md` | 閱讀 → 複製話術發群 |
| `docs/market-ninja-guide.md` | 閱讀 → 學會抓數據 |
| `docs/carrd-landing-page-copy.md` | 複製文案 → 貼進 Carrd |
| `data/data-collection-template.csv` | 每天填入新數據 |
| `src/process_ozon_data_v2.py` | 雙擊 run.bat 選擇模式執行 |
| `sql/schema.sql` | Phase 2 才用到，現在不用管 |

---

## 十二、快速參考卡（剪下保存）

```
┌─────────────────────────────────────────────────────────────┐
│  OzonMonitorDashboard — 每日 30 分鐘流程                    │
├─────────────────────────────────────────────────────────────┤
│  1. Ozon 搜：кухонная мойка нержавеющая сталь              │
│  2. Market Ninja 抓 8 個 SKU                               │
│  3. 填入 data-collection-template.csv                      │
│  4. 雙擊 run.bat → [2] --simple                            │
│  5. 看 output/ 裡的圖表和報告                               │
│  6. Canva 做 PDF → 發微信群                                 │
│                                                             │
│  驗證目標：48 小時內有人說「願意付費」                       │
│  遇到問題：見說明書第六章「疑難排解」                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 常見問題速查

| 問題 | 答案 |
|---|---|
| 腳本跑不起來 | `pip install -r requirements.txt` |
| 找不到 CSV | 把 Market Ninja 數據存為 `data/ozon_data.csv` |
| 圖表中文亂碼 | Windows 需安裝中文字體，或忽略亂碼不影響數值 |
| 不知道 Market Ninja 怎麼用 | 見 `docs/market-ninja-guide.md` |
| 不知道發什麼話術 | 見 `docs/phase1-community-messaging.md` |
| 不知道報告怎麼做 | 見 `docs/phase1-report-template.md` |
| 驗證成功標準是什麼 | 見上方第九節 |
| 想建 Landing Page | 見 `docs/carrd-landing-page-copy.md` |

---

**最後更新**：2026-07-07
**下一步動作**：今天就去抓第一筆數據
