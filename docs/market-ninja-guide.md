# Market Ninja 快速上手指南

**用途**：在 5 分鐘內學會用 Market Ninja 抓取 Ozon 商品的價格、評價、庫存數據
**適用場景**：Phase 1 半自動報告的數據收集

---

## 一、安裝（5 分鐘）

1. 打開 Chrome 或 Edge
2. 訪問 Chrome Web Store 搜尋 **「Marketplace Data Collector」** 或 **「Market Ninja」**
   - 關鍵詞：`Ozon data collector`、`Ozon price tracker`
   - 如果搜不到，試：`Ozon Seller Tools`
3. 安裝後點擊右上角擴充套件圖標
4. 首次使用需要輸入 API key（收費功能，但有免費試用額度）

**替代方案**：如果 Market Ninja 找不到或要付費，用 **WebScraper.io**（Chrome 免費擴充套件，原理相同）

---

## 二、抓數據流程

### 目標：抓 8 個熱門不鏽鋼水槽 SKU

**Step 1：搜尋目標商品**

在 Ozon 搜尋欄輸入：
```
кухонная мойка нержавеющая сталь
```
或精準尺寸：
```
кухонная мойка 50x50 нержавеющая
кухонная мойка 60x45 нержавеющая
```

**Step 2：選擇目標 SKU**

在搜尋結果中選 8 個商品，標準：
- ✅ 評價數 > 100（說明有穩定銷量）
- ✅ 最近 30 天內有更新（說明仍在售）
- ✅ 不同尺寸/價格區間（增加報告多樣性）

對每個 SKU 記錄：
- 商品連結
- SKU ID（URL 裡的數字，例如 `https://ozon.ru/product/xxx-123456789` 中的 `123456789`）
- 商品名稱（中文或俄語都行）
- 尺寸規格

**Step 3：用 Market Ninja 抓取**

對每個 SKU：
1. 進入商品頁
2. 點擊 Market Ninja 擴充套件圖標
3. 選擇「抓取當前頁面」
4. 等待 3–5 秒，數據自動顯示
5. 記錄到 [data-collection-template.csv](data-collection-template.csv)

**抓哪些欄位**：
| 欄位 | Market Ninja 顯示名 |
|---|---|
| 當前價格 | Current Price |
| 原價 | Original Price / List Price |
| 折扣 % | Discount % |
| 評價數 | Reviews Count |
| 平均評分 | Rating |
| 庫存數量 | Stock / Quantity |
| 賣家數 | Sellers Count |
| 商品名稱 | Product Name |

**Step 4：每天同一時間重複**

建議時間：晚上 8–10 點（俄羅斯時間下午，價格最穩定）

連續抓 3–5 天後數據就有趨勢了。

---

## 三、免費替代工具（如果 Market Ninja 不好用）

### 替代 1：WebScraper.io（完全免費）

1. 安裝 Chrome 擴充套件 WebScraper
2. 打開 Ozon 商品頁
3. 開啟 WebScraper → 點「Create Sitemap」
4. 用滑鼠點選要抓的欄位（價格、評價等）
5. 點「Scrape」→ 導出 CSV

**優點**：完全免費，無需 API key
**缺點**：需要自己設定，學習曲線 10–15 分鐘

### 替代 2：手動記錄（最簡單但最慢）

如果不想折騰工具：
1. 打開商品頁
2. 直接把數據填進 [data-collection-template.csv](data-collection-template.csv)
3. 每次手動記錄（適合抓 5–8 個 SKU × 5 天 = 40 筆記錄）

---

## 四、數據品質檢查

抓完數據後檢查：

```
□ 價格是否為 0 或異常高（> 100,000₽）→ 可能是顯示問題，跳過
□ 評價數是否為空 → 可能商品已下架，跳過
□ 折扣是否為 0% 但有划線原價 → 正常
□ 折扣是否 > 50% → 可能為促銷特價，標註「促銷期間」
```

---

## 五、快速 FAQ

**Q：Market Ninja 要多少錢？**
A：有免費試用額度（約 100 次/月），Phase 1 驗證夠用。如果不夠，聯繫客服說明是做學術研究，有些優惠。

**Q：抓數據會被 Ozon 封嗎？**
A：少量抓取（每天 < 50 次）一般不會。但避免短時間內瘋狂刷新頁面。

**Q：我完全不懂技術，可以用嗎？**
A：可以。Market Ninja 和 WebScraper 都是「點一下就抓」，不需要寫代碼。

**Q：抓到的數據放哪裡？**
A：直接填進 [data-collection-template.csv](data-collection-template.csv)，我給你準備好了結構。
