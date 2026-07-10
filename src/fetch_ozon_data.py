"""
追蹤 Ozon SKU 價格歷史，寫入 data/sku_history.csv
用法：
  python src/fetch_ozon_data.py              # 抓取 watchlist 所有 SKU
  python src/fetch_ozon_data.py --all        # 搜尋關鍵詞 + watchlist
  python src/fetch_ozon_data.py --sku 1234567890  # 只抓單個 SKU
"""

import csv
import json
import re
import ssl
import time
import urllib.parse
import urllib.request
from datetime import date, datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_CSV = BASE_DIR / "data" / "sku_history.csv"
WATCHLIST_MD = BASE_DIR / "data" / "sku_watchlist.md"

SEARCH_KEYWORDS = [
    "кухонная мойка нержавеющая сталь 60x45",
    "кухонная мойка нержавеющая сталь 50x50",
    "кухонная мойка нержавеющая сталь 60x50",
    "мойка из нержавеющей стали Gerhome 60x45",
    "кухонная мойка нержавеющая сталь 50x45",
    "мойка нержавейка с PVD покрытием",
    "двойная мойка нержавеющая сталь 60x45",
    "кухонная мойка 70x50 нержавеющая",
]

# 預設從 watchlist 抓
DEFAULT_SKUS = [
    1582926418,  # Hoffger 6045 Satin
    2772285088,  # Zeka 50x50 PVD
    1575180431,  # Hoffger 6050 Satin
    2563839826,  # Gerhome 60x45
    1574851567,  # Hoffger 5045 Satin
    2633900528,  # Zeka 60x50 PVD 黑
    4573747269,  # 2-chashi 0604
    3558200862,  # Zeka TH 70x50 PVD
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7,zh-CN;q=0.6,zh;q=0.5",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Cache-Control": "max-age=0",
    "Referer": "https://www.ozon.ru/",
    "Origin": "https://www.ozon.ru",
}


def fetch_json(url, data=None, timeout=20):
    """獲取 JSON 內容，處理 Ozon 的反爬重定向"""
    ctx = ssl.create_default_context()
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers={**HEADERS, "Content-Type": "application/json"}, method="POST")
    else:
        req = urllib.request.Request(url, headers=HEADERS)

    # 跟隨重定向
    max_redirects = 5
    for _ in range(max_redirects):
        try:
            with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
                content = resp.read()
                if resp.headers.get('Content-Encoding') == 'gzip':
                    import gzip
                    content = gzip.decompress(content)
                return json.loads(content.decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 307, 308):
                location = e.headers.get('Location')
                if location:
                    if location.startswith('http'):
                        url = location
                    else:
                        url = 'https://www.ozon.ru' + location
                    req = urllib.request.Request(url, headers=HEADERS)
                    continue
            raise

    return None


def fetch_html(url, timeout=20):
    """獲取 HTML 內容，處理 Ozon 的反爬重定向"""
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={**HEADERS, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"})

    # 跟隨重定向，最多 5 次
    max_redirects = 5
    for _ in range(max_redirects):
        try:
            req.add_header("Host", "www.ozon.ru")
            with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
                # Ozon 有時返回壓縮內容
                content = resp.read()

                # 嘗試解壓縮
                if resp.headers.get('Content-Encoding') == 'gzip':
                    import gzip
                    content = gzip.decompress(content)

                return content.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 307, 308):
                # 獲取重定向 URL
                location = e.headers.get('Location')
                if location:
                    if location.startswith('http'):
                        url = location
                    else:
                        url = 'https://www.ozon.ru' + location
                    req = urllib.request.Request(url, headers=HEADERS)
                    continue
            raise

    return ""


def parse_search_html(html):
    """從搜尋頁 HTML 解析商品卡片"""
    products = []
    # Ozon 常在 data-state 或 tileGridDesktop 裡嵌 JSON
    for match in re.finditer(r'data-state="([^"]+)"', html):
        try:
            raw = match.group(1).replace("&quot;", '"').replace("&amp;", "&")
            state = json.loads(raw)
        except json.JSONDecodeError:
            continue
        items = []
        if isinstance(state, dict):
            items = state.get("items") or state.get("products") or []
            if "tile" in state and isinstance(state["tile"], list):
                items.extend(state["tile"])
        for item in items:
            if not isinstance(item, dict):
                continue
            sku_id = item.get("sku") or item.get("id") or item.get("productId")
            name = item.get("title") or item.get("name") or ""
            price = None
            original = None
            rating = None
            reviews = None
            link = item.get("link") or item.get("url") or ""
            if isinstance(item.get("price"), dict):
                price = item["price"].get("price") or item["price"].get("finalPrice")
                original = item["price"].get("originalPrice") or item["price"].get("price")
            elif isinstance(item.get("price"), (int, float)):
                price = item["price"]
            if isinstance(item.get("rating"), dict):
                rating = item["rating"].get("totalScore") or item["rating"].get("rating")
                reviews = item["rating"].get("count") or item["rating"].get("reviewsCount")
            elif item.get("rating") is not None:
                rating = item.get("rating")
            reviews = reviews or item.get("reviewsCount") or item.get("reviewCount")
            if sku_id and name:
                products.append({
                    "sku_id": str(sku_id),
                    "sku_name": str(name).strip(),
                    "sku_url": f"https://www.ozon.ru{link}" if link.startswith("/") else (link or f"https://www.ozon.ru/product/-{sku_id}/"),
                    "price_rub": _to_num(price),
                    "original_price_rub": _to_num(original) or _to_num(price),
                    "review_count": _to_num(reviews) or 0,
                    "rating": _to_num(rating) or 0,
                    "size": _extract_size(name),
                })
    # 備用：從 HTML 直接抓 product 連結
    if not products:
        for m in re.finditer(r'href="(/product/[^"]+-(\d{6,})/)"', html):
            link, sku_id = m.group(1), m.group(2)
            products.append({
                "sku_id": sku_id,
                "sku_name": "",
                "sku_url": f"https://www.ozon.ru{link}",
                "price_rub": 0,
                "original_price_rub": 0,
                "review_count": 0,
                "rating": 0,
                "size": "",
            })
    return products


def parse_product_html(html, sku_id, url):
    """從商品頁解析詳細數據"""
    name = ""
    price = 0
    original = 0
    reviews = 0
    rating = 0
    in_stock = True
    seller_count = 1

    title_m = re.search(r'<title>([^<]+)</title>', html)
    if title_m:
        name = title_m.group(1).replace(" — купить на Ozon", "").replace(" - купить на Ozon", "").strip()

    for match in re.finditer(r'data-state="([^"]+)"', html):
        try:
            raw = match.group(1).replace("&quot;", '"').replace("&amp;", "&")
            state = json.loads(raw)
        except json.JSONDecodeError:
            continue
        blob = json.dumps(state, ensure_ascii=False)
        if "price" in blob.lower() or "review" in blob.lower() or "rating" in blob.lower():
            price = price or _dig(state, ["price", "finalPrice", "cardPrice", "priceValue", "value"])
            original = original or _dig(state, ["originalPrice", "oldPrice", "price", "value"])
            reviews = reviews or _dig(state, ["reviewsCount", "reviewCount", "count", "commentsCount"])
            rating = rating or _dig(state, ["totalScore", "rating", "score"])
            if "stock" in blob.lower() or "availability" in blob.lower():
                avail = _dig(state, ["availability", "stock", "isAvailable"])
                if avail is not None:
                    in_stock = bool(avail) if isinstance(avail, bool) else str(avail).lower() not in ("false", "0", "outofstock", "нет")

    # 備用 regex
    if not reviews:
        m = re.search(r'"reviewsCount"\s*:\s*(\d+)', html)
        if m:
            reviews = int(m.group(1))
    if not rating:
        m = re.search(r'"totalScore"\s*:\s*([\d.]+)', html)
        if m:
            rating = float(m.group(1))
    if not price:
        m = re.search(r'"price"\s*:\s*(\d+)', html)
        if m:
            price = int(m.group(1))

    # 嘗試找賣家數
    seller_m = re.search(r'"sellerCount"\s*:\s*(\d+)', html)
    if seller_m:
        seller_count = int(seller_m.group(1))

    return {
        "sku_id": str(sku_id),
        "sku_name": name or f"SKU {sku_id}",
        "sku_url": url,
        "price_rub": _to_num(price) or 0,
        "original_price_rub": _to_num(original) or _to_num(price) or 0,
        "review_count": int(_to_num(reviews) or 0),
        "rating": float(_to_num(rating) or 0),
        "size": _extract_size(name),
        "seller_count": seller_count,
        "in_stock": in_stock,
    }


def _dig(obj, keys):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in keys and isinstance(v, (int, float, str)) and str(v).replace(".", "").isdigit():
                return v
            found = _dig(v, keys)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = _dig(item, keys)
            if found is not None:
                return found
    return None


def _to_num(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return val
    s = re.sub(r"[^\d.]", "", str(val))
    return float(s) if s else None


def _extract_size(name):
    m = re.search(r"(\d{2,3})\s*[xх×]\s*(\d{2,3})", name, re.I)
    return f"{m.group(1)}x{m.group(2)}cm" if m else ""


def search_products(keyword):
    encoded = urllib.parse.quote(keyword)
    url = f"https://www.ozon.ru/search/?text={encoded}&from_global=true"
    print(f"  搜尋：{keyword}")
    html = fetch_html(url)
    return parse_search_html(html)


def enrich_product(product):
    url = product["sku_url"]
    print(f"    詳情：{product['sku_id']}")
    html = fetch_html(url)
    detail = parse_product_html(html, product["sku_id"], url)
    for k, v in detail.items():
        if v or product.get(k) in (None, "", 0):
            product[k] = v
    time.sleep(1)
    return product


def get_product_info(sku_id):
    """抓取單個 SKU 的最新資訊"""
    url = f"https://www.ozon.ru/product/-{sku_id}/"
    print(f"    抓取：{sku_id}")

    # 嘗試從搜尋頁獲取（繞過商品頁限制）
    search_url = f"https://www.ozon.ru/search/?text={sku_id}"
    try:
        html = fetch_html(search_url)
        # 從搜尋結果解析
        products = parse_search_html(html)
        for p in products:
            if p['sku_id'] == str(sku_id):
                # 找到了，再用 product URL 抓詳細
                html = fetch_html(url)
                detail = parse_product_html(html, sku_id, url)
                # 合併數據
                for k, v in detail.items():
                    if v or p.get(k) in (None, "", 0):
                        p[k] = v
                return p
        # 找不到就用搜尋結果的數據
        if products:
            return products[0]
    except Exception as e:
        print(f"    ⚠️ 失敗：{e}")

    # 最後嘗試直接抓商品頁
    try:
        html = fetch_html(url)
        return parse_product_html(html, sku_id, url)
    except Exception as e:
        print(f"    ⚠️ 直接抓取也失敗：{e}")
        return None


def append_to_history(rows):
    """追加一行到歷史記錄 CSV"""
    HISTORY_CSV.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "date", "time", "sku_id", "sku_name", "sku_url", "size",
        "price_rub", "original_price_rub", "discount_pct",
        "review_count", "rating", "seller_count", "in_stock",
        "price_change_pct", "review_change",
    ]

    file_exists = HISTORY_CSV.exists()

    with open(HISTORY_CSV, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(rows)

    return len(rows)


def create_manual_template():
    """當網路無法訪問 Ozon 時，生成手動填寫模板"""
    print("\n⚠️ 無法直接從 Ozon 抓取數據")
    print("請使用 Market Ninja 瀏覽器擴充套件手動記錄數據\n")

    template_path = HISTORY_CSV.parent / "manual_entry_template.csv"
    fieldnames = [
        "date", "time", "sku_id", "sku_name", "sku_url", "size",
        "price_rub", "original_price_rub", "discount_pct",
        "review_count", "rating", "seller_count", "in_stock",
    ]

    with open(template_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        today = date.today().isoformat()
        now_time = datetime.now().strftime("%H:%M:%S")

        for sku_id in DEFAULT_SKUS:
            writer.writerow({
                "date": today,
                "time": now_time,
                "sku_id": sku_id,
                "sku_name": "",
                "sku_url": f"https://www.ozon.ru/product/-{sku_id}/",
                "size": "",
                "price_rub": "",
                "original_price_rub": "",
                "discount_pct": "",
                "review_count": "",
                "rating": "",
                "seller_count": "",
                "in_stock": "",
            })

    print(f"✅ 模板已生成：{template_path}")
    print("   請填入價格、評價數後，使用以下命令追加到歷史：")
    print(f"   python -c \"import pandas as pd; df=pd.read_csv('{template_path}'); df.to_csv('{HISTORY_CSV}', mode='a', header=False, index=False)\"")


def get_previous_price(sku_id):
    """獲取上次記錄的價格（用於計算變化）"""
    if not HISTORY_CSV.exists():
        return None

    with open(HISTORY_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        prev_price = None
        prev_reviews = None
        for row in reader:
            if row["sku_id"] == str(sku_id):
                prev_price = float(row["price_rub"]) if row["price_rub"] else None
                prev_reviews = int(row["review_count"]) if row["review_count"] else None

        # 只返回最近一次記錄
        return prev_price, prev_reviews


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Ozon SKU 價格追蹤")
    parser.add_argument("--sku", type=int, nargs="+", help="指定 SKU ID")
    parser.add_argument("--all", action="store_true", help="搜尋關鍵詞 + 追蹤 watchlist")
    parser.add_argument("--today", action="store_true", help="只抓今天 watchlist（預設）")
    args = parser.parse_args()

    print("=" * 50)
    print(f"Ozon SKU 追蹤 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    today = date.today().isoformat()
    now_time = datetime.now().strftime("%H:%M:%S")
    sku_ids = []

    # 決定要抓哪些 SKU
    if args.sku:
        sku_ids = args.sku
        print(f"\n📌 指定抓取 {len(sku_ids)} 個 SKU")
    elif args.all:
        # 先搜尋關鍵詞找新品
        seen = set()
        for kw in SEARCH_KEYWORDS:
            try:
                items = search_products(kw)
                for item in items:
                    sid = item["sku_id"]
                    if sid not in seen:
                        seen.add(sid)
                time.sleep(1.5)
            except Exception as e:
                print(f"  ⚠️ 搜尋失敗：{e}")

        # 再加 watchlist
        sku_ids = list(seen) + DEFAULT_SKUS
        print(f"\n📌 共追蹤 {len(sku_ids)} 個 SKU（{len(seen)} 搜尋 + {len(DEFAULT_SKUS)} watchlist）")
    else:
        # 預設：只抓 watchlist
        sku_ids = DEFAULT_SKUS
        print(f"\n📌 追蹤 watchlist 的 {len(sku_ids)} 個 SKU")

    rows = []
    for sku_id in sku_ids:
        product = get_product_info(sku_id)
        if not product or product["price_rub"] == 0:
            continue

        # 計算價格變化
        prev_price, prev_reviews = get_previous_price(sku_id)
        price_change = 0
        review_change = 0

        if prev_price and prev_price > 0:
            price_change = round((product["price_rub"] - prev_price) / prev_price * 100, 1)
        if prev_reviews is not None:
            review_change = product["review_count"] - prev_reviews

        # 計算折扣
        original = product["original_price_rub"] or product["price_rub"]
        discount = round((original - product["price_rub"]) / original * 100, 1) if original > product["price_rub"] else 0

        rows.append({
            "date": today,
            "time": now_time,
            "sku_id": product["sku_id"],
            "sku_name": product["sku_name"][:100],
            "sku_url": product["sku_url"],
            "size": product.get("size", ""),
            "price_rub": int(product["price_rub"]),
            "original_price_rub": int(original),
            "discount_pct": discount,
            "review_count": int(product["review_count"]),
            "rating": round(product["rating"], 1),
            "seller_count": int(product.get("seller_count", 1)),
            "in_stock": "yes" if product.get("in_stock", True) else "no",
            "price_change_pct": price_change,
            "review_change": review_change,
        })

        time.sleep(1.5)

    if not rows:
        print("\n❌ 沒有抓到任何數據")
        print("\n可能原因：")
        print("1. 網路無法訪問 Ozon.ru（IP 被封或地區限制）")
        print("2. Ozon 更換了頁面結構")
        print("\n解決方案：")
        print("1. 檢查網路是否能打開 https://www.ozon.ru")
        print("2. 使用 Market Ninja 瀏覽器擴充抓取數據")
        print("3. 或使用 VPN 切換 IP")

        # 生成手動填寫模板
        create_manual_template()
        return

    count = append_to_history(rows)
    print(f"\n✅ 已追加 {count} 筆記錄 → {HISTORY_CSV}")

    # 顯示價格變化摘要
    changes = [r for r in rows if r["price_change_pct"] != 0]
    if changes:
        print(f"\n📊 價格變化（{len(changes)} 個）：")
        for r in sorted(changes, key=lambda x: abs(x["price_change_pct"]), reverse=True)[:5]:
            arrow = "↑" if r["price_change_pct"] > 0 else "↓"
            print(f"  {arrow} {r['sku_name'][:40]} | {r['price_change_pct']:+.1f}% ({r['price_rub']}₽)")
    else:
        print("\n📊 今日無價格變化")

    # 顯示評價變化
    review_changes = [r for r in rows if r["review_change"] > 0]
    if review_changes:
        print(f"\n📈 新增評價（{len(review_changes)} 個）：")
        for r in sorted(review_changes, key=lambda x: x["review_change"], reverse=True)[:5]:
            print(f"  +{r['review_change']} {r['sku_name'][:40]}")


if __name__ == "__main__":
    main()