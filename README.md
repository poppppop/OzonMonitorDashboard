# OzonMonitorDashboard

**俄羅斯電商競品監控工具** — 專為中國 Ozon 卖家打造

> 用數據說話，讓競爭不再盲目。

---

## 項目概述

做一個給中國 Ozon 卖家用的競品監控 Dashboard（中文介面 + 微信警報 + 按月費訂閱）。

**切入點**：賣「鏟子」（數據工具）給正在俄羅斯 Ozon「淘金」的潮汕/揭陽卖家。

---

## 專案狀態

| 階段 | 狀態 | 內容 |
|---|---|---|
| 市場調研 | ✅ 完成 | 確認市場空白、競品分析（TimNekk 等工具都不足）、渠道定位 |
| 執行計劃 | ✅ 完成 | v2 版本，含驗證標準、定價策略、風險緩解 |
| **Phase 1 工具鏈** | ✅ 完成 | Market Ninja 指南、數據模板、Python v2 腳本、話術、Carrd 文案 |
| Phase 1 驗證 | ⏳ **立即可執行** | 今天/明天就能抓數據做報告發群測試 |
| Phase 2 開發 | ⏸️ 待啟動 | MVP 開發（需 Phase 1 驗證通過後開始） |
| Beta 測試 | ⏸️ 待啟動 | 邀請 Phase 1 用戶試用 |
| 正式上線 | ⏸️ 待啟動 | Freemium + 收費 |

---

## 專案結構

```
E:\OzonMonitorDashboard\
├── charlie-munger-sell-shovels-curried-cocke.md   # 執行計劃（主檔，v2）
├── README.md                                        # 本檔
│
├── docs/                                            # 文件
│   ├── phase1-report-template.md                    # 半自動報告模板（PDF 結構）
│   ├── phase1-community-messaging.md                # 社群話術（微信群/論壇/訪談）
│   ├── market-ninja-guide.md                        # Market Ninja 快速上手指南
│   └── carrd-landing-page-copy.md                  # Carrd Landing Page 完整文案
│
├── data/                                            # 數據
│   └── data-collection-template.csv                 # 數據記錄模板
│
├── sql/                                             # 數據庫
│   └── schema.sql                                  # PostgreSQL 數據模型
│
├── src/                                             # 程式碼
│   ├── analyze.py                                 # 原始分析腳本
│   └── process_ozon_data_v2.py                     # 增強版腳本（推薦使用）
│
├── output/                                          # 分析輸出（自動生成）
│
├── requirements.txt                                 # Python 依賴
├── run.bat                                          # Windows 快速啟動
└── run.ps1                                          # PowerShell 快速啟動
```

---

## 🚀 今天就能開始（48 小時拿到真實反饋）

### Step 1：安裝工具（5 分鐘）
1. 安裝 **Market Ninja** 瀏覽套件 → [docs/market-ninja-guide.md](docs/market-ninja-guide.md)
2. 安裝 **Python 3.8+** → [python.org/downloads](https://www.python.org/downloads/)
3. 雙擊 `run.bat` 自動安裝依賴

### Step 2：抓數據（20 分鐘 × 3 天）

**Ozon 熱門搜尋關鍵詞（直接複製到 Ozon 搜尋欄）：**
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

**挑選 SKU 原則：**
- ✅ 評價數 ≥ 300
- ✅ 有「有貨」標示
- ✅ 優先選有 PVD 塗層或雙槽的熱門款

**操作：**
1. 用 Market Ninja 抓取每個商品：當前價格、原價、評價數、賣家數
2. 填入 [data/data-collection-template.csv](data/data-collection-template.csv)
3. 每天固定時間（建議晚上 9 點）重複，連續 **3–5 天**

### Step 3：跑分析（1 分鐘）
```bash
# 簡潔模式（推薦 Phase 1 快速驗證）
python src/process_ozon_data_v2.py --csv ozon_data.csv --simple

# 完整模式（生成所有輸出）
python src/process_ozon_data_v2.py --csv ozon_data.csv
```

### Step 4：生成報告（10 分鐘）
腳本自動輸出：
- 📊 `output/price_trend.png` — 價格走勢圖
- 📈 `output/review_growth.png` — 評價增速圖
- 📝 `docs/reports/report_simple_*.txt` — 簡潔文字報告

用 Canva 或 PowerPoint 把圖表拼成 PDF → [docs/phase1-report-template.md](docs/phase1-report-template.md)

### Step 5：發群測試（今天就能做）
用 [docs/phase1-community-messaging.md](docs/phase1-community-messaging.md) 的話術發到微信群

**目標**：48 小時內拿到「有人願意付費」的信號

---

## 快速連結

| 文件 | 用途 |
|---|---|
| [執行計劃](charlie-munger-sell-shovels-curried-cocke.md) | 完整 v2 計劃，含驗證標準、定價、風險 |
| [報告模板](docs/phase1-report-template.md) | PDF 報告結構，直接套用 |
| [社群話術](docs/phase1-community-messaging.md) | 微信群/論壇/訪談話術 |
| [Market Ninja 指南](docs/market-ninja-guide.md) | 5 分鐘上手抓數據 |
| [Carrd Landing Page 文案](docs/carrd-landing-page-copy.md) | 完整 Landing Page 文案，直接複製使用 |
| [數據模板](data/data-collection-template.csv) | 每天填數據的 CSV |
| [分析腳本 v2](src/process_ozon_data_v2.py) | 增強版腳本，推薦使用 |
| [數據模型](sql/schema.sql) | Phase 2 開發用的 SQL |

---

## 核心差異化

| 維度 | 現有開源方案（TimNekk 等） | 我們 |
|---|---|---|
| 語言 | 英文/俄文 | 中文 |
| 警報推送 | 無 | 微信直接推送 |
| 評價追蹤 | 無 | 評價增速（銷量 proxy） |
| 技術棧 | Selenium（脆弱） | 官方 API + 商業數據（穩定） |
| 介面 | 原始數據 | 可視化 Dashboard |
| 目標用戶 | 個人用戶 | 中國 Ozon 卖家（商業化） |

---

## 聯繫

微信：XXXXXX（待填入）
