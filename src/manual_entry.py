"""
手動輸入今日數據
用法：python src/manual_entry.py
"""

import csv
from datetime import date, datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_CSV = BASE_DIR / "data" / "sku_history.csv"

SKUS = [
    (1582926418, "Hoffger 6045 Satin", "60x45cm"),
    (2772285088, "Zeka 50x50 PVD", "50x50cm"),
    (1575180431, "Hoffger 6050 Satin", "60x50cm"),
    (2563839826, "Gerhome 60x45", "60x45cm"),
    (1574851567, "Hoffger 5045 Satin", "50x45cm"),
    (2633900528, "Zeka 60x50 PVD 黑", "60x50cm"),
    (4573747269, "2-chashi 0604 雙槽", "60x45cm"),
    (3558200862, "Zeka TH 70x50 PVD", "70x50cm"),
]

def get_previous(sku_id):
    """獲取上次記錄的價格和評價"""
    if not HISTORY_CSV.exists():
        return None, None

    with open(HISTORY_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        prev_price = None
        prev_reviews = None
        for row in reader:
            if row["sku_id"] == str(sku_id):
                if row["price_rub"]:
                    prev_price = float(row["price_rub"])
                if row["review_count"]:
                    prev_reviews = int(float(row["review_count"]))

        return prev_price, prev_reviews


def main():
    print("=" * 50)
    print("OzonMonitor - 手動輸入今日數據")
    print("=" * 50)

    today = date.today().isoformat()
    now = datetime.now().strftime("%H:%M:%S")

    rows = []
    print(f"\n日期：{today}\n")

    for sku_id, name, size in SKUS:
        prev_price, prev_reviews = get_previous(sku_id)

        print(f"【{name}】{size}")
        print(f"  上次價格：{prev_price:.0f}₽ | 上次評價：{prev_reviews}")
        print(f"  URL: https://www.ozon.ru/product/-{sku_id}/")

        price = input("  現價 (₽): ").strip()
        if not price:
            price = "0"
        reviews = input("  評價數: ").strip()
        if not reviews:
            reviews = "0"
        rating = input("  評分 (4.8): ").strip()
        if not rating:
            rating = "4.8"
        original = input("  原價 (₽): ").strip()
        if not original:
            original = price

        price = int(price)
        reviews = int(reviews)
        rating = float(rating)
        original = int(original)

        # 計算變化
        price_change = 0
        review_change = 0
        if prev_price and prev_price > 0:
            price_change = round((price - prev_price) / prev_price * 100, 1)
        if prev_reviews is not None:
            review_change = reviews - prev_reviews

        discount = round((original - price) / original * 100, 1) if original > price else 0

        rows.append({
            "date": today,
            "time": now,
            "sku_id": sku_id,
            "sku_name": name,
            "sku_url": f"https://www.ozon.ru/product/-{sku_id}/",
            "size": size,
            "price_rub": price,
            "original_price_rub": original,
            "discount_pct": discount,
            "review_count": reviews,
            "rating": rating,
            "seller_count": 1,
            "in_stock": "yes",
            "price_change_pct": price_change,
            "review_change": review_change,
        })
        print()

    # 寫入 CSV
    HISTORY_CSV.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    file_exists = HISTORY_CSV.exists()

    with open(HISTORY_CSV, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(rows)

    print("=" * 50)
    print(f"✅ 已保存 {len(rows)} 筆記錄")
    print(f"   檔案：{HISTORY_CSV}")
    print("=" * 50)

    # 顯示變化摘要
    changes = [r for r in rows if r["price_change_pct"] != 0 or r["review_change"] != 0]
    if changes:
        print("\n📊 今日變化：")
        for r in changes:
            if r["price_change_pct"] != 0:
                arrow = "↑" if r["price_change_pct"] > 0 else "↓"
                print(f"  {r['sku_name']}: 價格 {arrow}{abs(r['price_change_pct']):.1f}%")
            if r["review_change"] > 0:
                print(f"  {r['sku_name']}: 評價 +{r['review_change']}")
    else:
        print("\n📊 今日無價格變化")

    print("\n運行以下命令生成報告：")
    print("  python src/process_ozon_data_v2.py --history")


if __name__ == "__main__":
    main()
