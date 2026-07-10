"""
將 Market Ninja 導出的 CSV 合併進 data/ozon_data.csv
用法：python src/import_market_ninja.py
"""

import csv
import re
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV_DIR = BASE / "CSV"
OUTPUT = BASE / "data" / "ozon_data.csv"
WATCHLIST = BASE / "data" / "ozon_data.csv"


def extract_size(name):
    m = re.search(r"(\d{2,3})\s*[xх×]\s*(\d{2,3})", name, re.I)
    return f"{m.group(1)}x{m.group(2)}cm" if m else ""


def load_market_ninja_exports(watch_ids=None):
    """讀取 CSV 目錄下所有 Market Ninja 導出檔（支援從搜尋結果大檔中匹配監控 SKU）"""
    watch_ids = watch_ids or set()
    rows = {}
    skipped_bulk = []

    for path in sorted(CSV_DIR.glob("*.csv")):
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            file_rows = list(reader)

        if not file_rows:
            continue

        matched_in_file = 0
        for row in file_rows:
            sku = str(row.get("SKU", "")).strip()
            if not sku or sku == "SKU":
                continue
            # 搜尋結果大檔：只取監控清單內的 SKU
            if len(file_rows) > 5 and watch_ids and sku not in watch_ids:
                continue

            price = _num(row.get("特價")) or _num(row.get("價格"))
            original = _num(row.get("原價")) or _num(row.get("價格")) or price
            if not price and not _num(row.get("評價數")):
                continue

            discount = _num(row.get("折扣"))
            if discount is None and price and original and original > price:
                discount = round((original - price) / original * 100, 1)
            name = row.get("名稱", "")
            rows[sku] = {
                "sku_id": sku,
                "sku_name": name[:80],
                "sku_url": row.get("URL", ""),
                "size": extract_size(name),
                "price_rub": int(price) if price else "",
                "original_price_rub": int(original) if original else "",
                "discount_pct": discount if discount is not None else "",
                "review_count": int(_num(row.get("評價數")) or 0),
                "rating": _num(row.get("評分")) or "",
                "seller_count": 1,
                "in_stock": "true",
                "notes": f"from {path.name}",
            }
            matched_in_file += 1

        if len(file_rows) > 5 and matched_in_file == 0:
            skipped_bulk.append(path.name)

    if skipped_bulk:
        print(f"⚠️ 跳過搜尋結果大檔（未含監控 SKU）：{', '.join(skipped_bulk)}")

    return rows


def _num(val):
    if val is None or val == "" or val == "[PREMIUM]":
        return None
    try:
        return float(str(val).replace(",", ""))
    except ValueError:
        return None


def load_watchlist():
    """讀取現有 ozon_data.csv 的監控清單"""
    if not OUTPUT.exists():
        return []
    with open(OUTPUT, encoding="utf-8") as f:
        lines = [line for line in f if not line.startswith("#") and line.strip()]
    if len(lines) < 2:
        return []
    reader = csv.DictReader(lines)
    return [row for row in reader if row.get("sku_id")]


def main():
    watchlist = load_watchlist()
    today = date.today().isoformat()

    if not watchlist:
        print("❌ data/ozon_data.csv 沒有監控清單")
        return

    watch_ids = {str(w["sku_id"]).strip() for w in watchlist}
    exports = load_market_ninja_exports(watch_ids)
    updated = 0
    out_rows = []
    for w in watchlist:
        sku = str(w["sku_id"]).strip()
        merged = dict(w)
        merged["date"] = today
        if sku in exports:
            exp = exports[sku]
            for k, v in exp.items():
                if v != "" and v != 0:
                    merged[k] = v
            if not merged.get("size"):
                merged["size"] = w.get("size", "")
            updated += 1
        out_rows.append(merged)

    fieldnames = [
        "date", "sku_id", "sku_name", "sku_url", "size",
        "price_rub", "original_price_rub", "discount_pct",
        "review_count", "rating", "seller_count", "in_stock", "notes",
    ]
    with open(OUTPUT, "w", encoding="utf-8", newline="") as f:
        f.write("# Ozon 真實數據 — Market Ninja 自動合併\n")
        f.write("# 再導出新 CSV 到 CSV/ 後執行：python src/import_market_ninja.py\n\n")
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"✅ 已合併 {updated}/{len(watchlist)} 個 SKU → {OUTPUT}")
    for r in out_rows:
        status = "✅" if r.get("price_rub") else "⏳"
        reviews = r.get("review_count", "")
        print(f"  {status} {r['sku_id']} | 評價 {reviews} | 價格 {r.get('price_rub', '待填')}")


if __name__ == "__main__":
    main()