"""
OzonMonitor - 增強版數據分析腳本 v2
用途：讀取 CSV → 計算價格變化 + 評價增速 → 生成圖表 + 文字報告

使用方法：
  # 簡潔模式（推薦 Phase 1 快速驗證）
  python process_ozon_data_v2.py --csv ozon_data.csv --simple

  # 完整模式（生成所有輸出）
  python process_ozon_data_v2.py --csv ozon_data.csv

  # Google Sheets 模式（需要 creds.json）
  python process_ozon_data_v2.py --use-sheets --sheet-id YOUR_SHEET_ID

作者：OzonMonitorDashboard
日期：2026-07-07
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import argparse
import os
import sys
from datetime import datetime
import json

# 設定中文字體
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 路徑設定
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, '..', 'output')
REPORT_DIR = os.path.join(BASE_DIR, '..', 'docs', 'reports')
DATA_DIR = os.path.join(BASE_DIR, '..', 'data')

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

# ============================================================
# 數據載入
# ============================================================

def peek_csv_rows(csv_path):
    """檢查 CSV 是否有有效數據行"""
    if not os.path.exists(csv_path):
        return 0
    df = pd.read_csv(csv_path, comment='#')
    return len(df.dropna(subset=['sku_id', 'date']))


def load_csv(csv_path):
    """從 CSV 檔案載入數據"""
    if not os.path.exists(csv_path):
        print(f"❌ 找不到檔案：{csv_path}")
        sys.exit(1)

    df = pd.read_csv(csv_path, comment='#')
    df = df.dropna(subset=['sku_id', 'date'])
    if len(df) == 0:
        print(f"❌ 檔案沒有有效數據：{csv_path}")
        print("請填入 sku_id 和 date 後再運行")
        sys.exit(1)
    df['date'] = pd.to_datetime(df['date'])

    numeric_cols = ['price_rub', 'original_price_rub', 'review_count', 'rating', 'seller_count']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    print(f"✅ 讀取成功：{len(df)} 筆記錄，{df['sku_id'].nunique()} 個 SKU")
    return df

def load_google_sheets(sheet_id):
    """從 Google Sheets 載入數據（需要 creds.json）"""
    try:
        import gspread
        from google.oauth2.service_account import Credentials
    except ImportError:
        print("❌ 需要先安裝：pip install gspread google-auth")
        sys.exit(1)

    scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
    creds = Credentials.from_service_account_file('creds.json', scopes=scopes)
    client = gspread.authorize(creds)

    sheet = client.open_by_key(sheet_id)
    df = pd.DataFrame(sheet.sheet1.get_all_records())
    df['date'] = pd.to_datetime(df['date'])
    print(f"✅ 從 Google Sheets 讀取成功：{len(df)} 筆記錄")
    return df

# ============================================================
# 數據處理
# ============================================================

def process_data(df):
    """處理數據：計算價格變化、評價增速"""
    df = df.sort_values(['sku_id', 'date'])

    # 基準日數據
    first_prices = df.groupby('sku_id')['price_rub'].first()
    first_reviews = df.groupby('sku_id')['review_count'].first()

    # 價格變化（相對基準日）
    df['price_vs_baseline'] = df.apply(
        lambda r: ((r['price_rub'] - first_prices[r['sku_id']]) / first_prices[r['sku_id']] * 100)
        if first_prices[r['sku_id']] > 0 else 0, axis=1
    )

    # 評價增速（相對基準日）
    df['review_growth_pct'] = df.apply(
        lambda r: ((r['review_count'] - first_reviews[r['sku_id']]) / first_reviews[r['sku_id']] * 100)
        if first_reviews[r['sku_id']] > 0 else 0, axis=1
    )

    return df

# ============================================================
# 報告生成
# ============================================================

def generate_simple_report(df, output_path):
    """生成簡潔文字報告（適合快速驗證）"""
    latest = df.sort_values('date', ascending=False).groupby('sku_id').first().reset_index()
    first = df.sort_values('date', ascending=True).groupby('sku_id').first().reset_index()

    sku_stats = []
    for _, row in latest.iterrows():
        sku_id = row['sku_id']
        sku_name = row.get('sku_name', f'SKU {sku_id}')[:30]
        first_row = first[first['sku_id'] == sku_id].iloc[0] if len(first[first['sku_id'] == sku_id]) > 0 else row

        price_change = ((row['price_rub'] - first_row['price_rub']) / first_row['price_rub'] * 100) if first_row['price_rub'] > 0 else 0
        review_change = row['review_growth_pct']

        sku_stats.append({
            'sku_id': sku_id,
            'sku_name': sku_name,
            'size': row.get('size', '-'),
            'price': row['price_rub'],
            'price_change': price_change,
            'review_count': row['review_count'],
            'review_growth': review_change
        })

    stats_df = pd.DataFrame(sku_stats)

    # 排序
    price_sorted = stats_df.sort_values('price_change', ascending=False)
    review_sorted = stats_df.sort_values('review_growth', ascending=False)

    # 生成報告
    report = f"""
=== Ozon 簡潔競品監控報告 ===
生成時間：{datetime.now().strftime('%Y-%m-%d %H:%M')}
監控 SKU 數：{len(stats_df)}
數據天數：{(df['date'].max() - df['date'].min()).days + 1} 天

【價格波動最大 Top 5】
"""
    for _, row in price_sorted.head(5).iterrows():
        arrow = '↑' if row['price_change'] > 0 else '↓'
        report += f"  {row['sku_name']:<25} {arrow} {abs(row['price_change']):.1f}%  ({row['price']:.0f}₽)\n"

    report += f"""
【評價增速 Top 5】
"""
    for _, row in review_sorted.head(5).iterrows():
        report += f"  {row['sku_name']:<25} +{row['review_growth']:.1f}%  ({row['review_count']:.0f}條)\n"

    report += f"""
【最新數據一覽】
"""
    for _, row in stats_df.iterrows():
        price_arrow = '↑' if row['price_change'] > 0 else ('↓' if row['price_change'] < 0 else '→')
        report += f"  {row['sku_name']:<25} 價格{price_arrow}{abs(row['price_change']):.1f}% | 評價+{row['review_growth']:.1f}%\n"

    report += f"""
---
OzonMonitor | 數據僅供參考，不構成商業建議
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"✅ 簡潔報告已保存：{output_path}")
    print(report)
    return report

def generate_full_report(df, output_path):
    """生成完整文字報告"""
    stats, latest = generate_stats(df)
    first = df.sort_values('date', ascending=True).groupby('sku_id').first().reset_index()

    report = f"""
================================================================================
              Ozon 不鏽鋼水槽 競品監控報告
              {stats['date_range']}（共 {stats['days_tracked']} 天）
================================================================================

【一、數據概覽】

監控 SKU 數量：{stats['total_skus']} 個
平均價格：{stats['avg_price']:.0f} ₽
平均評價數：{stats['avg_reviews']:.0f} 條
平均評分：{stats['avg_rating']:.1f} / 5.0

【二、評價增速排行】（評價增速 = 銷量 proxy）

"""

    ranking = stats['review_ranking'].dropna(subset=['growth_pct'])
    for i, row in ranking.iterrows():
        rank = list(ranking['growth_pct']).index(row['growth_pct']) + 1
        emojis = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣']
        emoji = emojis[rank - 1] if rank <= 5 else f'{rank}.'
        report += f"  {emoji} {row['sku_name'][:25]:<25} +{row['growth_pct']:.1f}%  ({row['first_review']:.0f} → {row['last_review']:.0f} 條)\n"

    report += f"""
【三、主要觀察】

"""

    if len(ranking) > 0:
        top_sku = ranking.iloc[0]
        report += f"• 評價增速最高：{top_sku['sku_name']}，{stats['days_tracked']} 天內評價增長 +{top_sku['growth_pct']:.1f}%\n"

    avg_growth = ranking['growth_pct'].mean() if len(ranking) > 0 else 0
    if avg_growth > 10:
        report += "• ✅ 該類目景氣，評價普遍高速增長\n"
    elif avg_growth > 5:
        report += "• 📊 該類目穩定增長，市場需求健康\n"
    else:
        report += "• ⚠️ 該類目評價增速放緩，建議觀望\n"

    report += f"""
================================================================================
【四、關於 OzonMonitor】

我正在開發一個給中國 Ozon 賣家用的競品監控工具：
✅ 自動追蹤 SKU 價格、評價數量、評價增速
✅ 價格變動 ±5% 以上即時微信推送
✅ 熱門尺寸/類目趨勢分析

目前在內測階段，歡迎有興趣的賣家一起測試！
微信：XXXXXX

================================================================================
報告生成時間：{datetime.now().strftime('%Y-%m-%d %H:%M')}
================================================================================
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"✅ 完整報告已保存：{output_path}")
    return report

def generate_stats(df):
    """生成統計數據"""
    latest = df.sort_values('date', ascending=False).groupby('sku_id').first().reset_index()

    stats = {
        'total_skus': df['sku_id'].nunique(),
        'date_range': f"{df['date'].min().strftime('%Y-%m-%d')} ~ {df['date'].max().strftime('%Y-%m-%d')}",
        'days_tracked': (df['date'].max() - df['date'].min()).days + 1,
        'avg_price': latest['price_rub'].mean(),
        'avg_reviews': latest['review_count'].mean(),
        'avg_rating': latest['rating'].mean(),
    }

    # 評價增速排行
    first_reviews = df.groupby('sku_id')['review_count'].first()
    last_reviews = df.groupby('sku_id')['review_count'].last()
    review_growth = pd.DataFrame({
        'sku_id': first_reviews.index,
        'first_review': first_reviews.values,
        'last_review': [last_reviews.get(sid, 0) for sid in first_reviews.index]
    })
    review_growth['sku_name'] = review_growth['sku_id'].map(
        dict(zip(df['sku_id'], df['sku_name']))
    )
    review_growth['growth_pct'] = ((review_growth['last_review'] - review_growth['first_review']) /
                                    review_growth['first_review'] * 100).round(1)
    review_growth = review_growth.sort_values('growth_pct', ascending=False)

    stats['review_ranking'] = review_growth
    return stats, latest

# ============================================================
# 圖表生成
# ============================================================

def create_charts(df, output_dir):
    """生成價格走勢圖和評價增速圖"""
    # 價格走勢圖
    fig, ax = plt.subplots(figsize=(12, 6))
    for sku_id in df['sku_id'].unique():
        sku_data = df[df['sku_id'] == sku_id].sort_values('date')
        name = str(sku_data['sku_name'].iloc[0])[:20]
        ax.plot(sku_data['date'], sku_data['price_rub'], marker='o', label=name, linewidth=2)
    ax.set_xlabel('日期')
    ax.set_ylabel('價格 (RUB)')
    ax.set_title('Ozon 不鏽鋼水槽 — 價格走勢')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    price_path = os.path.join(output_dir, 'price_trend.png')
    plt.savefig(price_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 價格走勢圖：{price_path}")

    # 評價增速圖
    fig, ax = plt.subplots(figsize=(12, 6))
    for sku_id in df['sku_id'].unique():
        sku_data = df[df['sku_id'] == sku_id].sort_values('date')
        name = str(sku_data['sku_name'].iloc[0])[:20]
        first_review = sku_data['review_count'].iloc[0]
        if first_review > 0:
            growth = ((sku_data['review_count'] - first_review) / first_review) * 100
            ax.plot(sku_data['date'], growth, marker='s', label=name, linewidth=2)
    ax.set_xlabel('日期')
    ax.set_ylabel('評價增速 (%)')
    ax.set_title('評價增速排行（銷量 Proxy）')
    ax.legend(loc='upper left', fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    review_path = os.path.join(output_dir, 'review_growth.png')
    plt.savefig(review_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 評價增速圖：{review_path}")

# ============================================================
# 主程式
# ============================================================

def main():
    parser = argparse.ArgumentParser(description='OzonMonitor 數據分析工具')
    parser.add_argument('--csv', type=str, help='CSV 檔案路徑（相對於 data 目錄）')
    parser.add_argument('--simple', action='store_true', help='簡潔模式（只輸出文字報告）')
    parser.add_argument('--use-sheets', action='store_true', help='從 Google Sheets 讀取')
    parser.add_argument('--sheet-id', type=str, help='Google Sheets ID')
    parser.add_argument('--history', action='store_true', help='歷史追蹤模式（讀取 sku_history.csv）')
    args = parser.parse_args()

    print("=" * 50)
    print("OzonMonitor 數據分析工具 v2")
    print("=" * 50)

    # 歷史追蹤模式
    if args.history:
        print("\n📊 載入歷史追蹤數據...")
        df = load_history_csv()

        timestamp = datetime.now().strftime('%Y%m%d_%H%M')

        print("\n📝 生成歷史追蹤報告...")
        report_path = os.path.join(REPORT_DIR, f'history_report_{timestamp}.txt')
        generate_history_report(df, report_path)

        print("\n🖼️ 生成圖表...")
        create_history_charts(df, OUTPUT_DIR)

        print("\n" + "=" * 50)
        print("✅ 歷史追蹤分析完成！")
        print("=" * 50)
        return

    # 載入數據
    if args.use_sheets:
        if not args.sheet_id:
            print("❌ 需要提供 --sheet-id")
            sys.exit(1)
        df = load_google_sheets(args.sheet_id)
    elif args.csv:
        csv_path = os.path.join(BASE_DIR, '..', 'data', args.csv)
        df = load_csv(csv_path)
    else:
        # 預設讀取有數據的 CSV（優先 ozon_data.csv，其次模板）
        data_dir = os.path.join(BASE_DIR, '..', 'data')
        df = None
        for default_name in ('ozon_data.csv', 'data-collection-template.csv'):
            default_csv = os.path.join(data_dir, default_name)
            if peek_csv_rows(default_csv) > 0:
                df = load_csv(default_csv)
                break
        if df is None:
            print("❌ 找不到有效數據，請填入 data/ozon_data.csv 或使用 --csv")
            sys.exit(1)

    # 跳過尚未填入價格/評價的 SKU（Day 1 常見）
    total = len(df)
    df = df[(df['price_rub'] > 0) & (df['review_count'] > 0)].copy()
    skipped = total - len(df)
    if skipped:
        print(f"⚠️ 跳過 {skipped} 個未填數據的 SKU（補齊後重新運行）")
    if len(df) == 0:
        print("❌ 沒有有效數據，請先用 Market Ninja 填入 price_rub 和 review_count")
        sys.exit(1)

    # 處理數據
    print("\n📊 處理數據...")
    df = process_data(df)

    # 生成輸出
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')

    if args.simple:
        # 簡潔模式
        simple_path = os.path.join(REPORT_DIR, f'report_simple_{timestamp}.txt')
        generate_simple_report(df, simple_path)
    else:
        # 完整模式
        print("\n📝 生成完整報告...")
        full_path = os.path.join(REPORT_DIR, f'report_full_{timestamp}.txt')
        generate_full_report(df, full_path)

        print("\n🖼️ 生成圖表...")
        create_charts(df, OUTPUT_DIR)

        # 保存處理後數據
        processed_path = os.path.join(OUTPUT_DIR, f'processed_data_{timestamp}.csv')
        df.to_csv(processed_path, index=False)
        print(f"✅ 處理後數據：{processed_path}")

    print("\n" + "=" * 50)
    print("✅ 分析完成！")
    print("=" * 50)

# ============================================================
# 歷史追蹤模式（新增）
# ============================================================

def load_history_csv():
    """載入歷史追蹤 CSV"""
    history_path = os.path.join(DATA_DIR, 'sku_history.csv')
    if not os.path.exists(history_path):
        print(f"❌ 找不到歷史檔案：{history_path}")
        print("請先運行：python src/fetch_ozon_data.py")
        sys.exit(1)

    df = pd.read_csv(history_path)
    df['date'] = pd.to_datetime(df['date'])

    numeric_cols = ['price_rub', 'original_price_rub', 'review_count', 'rating', 'seller_count',
                    'price_change_pct', 'review_change', 'discount_pct']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    print(f"✅ 歷史數據：{len(df)} 筆記錄，{df['sku_id'].nunique()} 個 SKU")
    return df


def generate_history_report(df, output_path):
    """生成歷史追蹤報告"""
    today = pd.Timestamp.today().normalize()
    yesterday = today - pd.Timedelta(days=1)

    # 今天和昨天的數據
    today_data = df[df['date'] == today]
    yesterday_data = df[df['date'] == yesterday]

    report = f"""
================================================================================
              Ozon SKU 價格追蹤報告
              {datetime.now().strftime('%Y-%m-%d %H:%M')}
================================================================================

【一、今日概覽】

監控 SKU 數：{df['sku_id'].nunique()} 個
追蹤天數：{(df['date'].max() - df['date'].min()).days + 1} 天
"""

    # 今日價格變化
    if len(today_data) > 0:
        price_changes = today_data[today_data['price_change_pct'] != 0].sort_values(
            'price_change_pct', ascending=False, key=abs
        )

        report += f"""
【二、今日價格變化】（{len(today_data)} 個 SKU）

"""
        if len(price_changes) > 0:
            for _, row in price_changes.iterrows():
                arrow = "↑" if row['price_change_pct'] > 0 else "↓"
                report += f"  {arrow} {row['sku_name'][:35]:<35} {row['price_change_pct']:+.1f}% → {row['price_rub']:.0f}₽\n"
        else:
            report += "  ✅ 今日無價格變化\n"

        # 今日評價變化
        review_changes = today_data[today_data['review_change'] > 0].sort_values(
            'review_change', ascending=False
        )
        if len(review_changes) > 0:
            report += f"""
【三、今日評價變化】

"""
            for _, row in review_changes.head(10).iterrows():
                report += f"  📈 {row['sku_name'][:35]:<35} +{row['review_change']:.0f} 評價\n"

    else:
        report += "\n⚠️ 今天還沒有數據，請先運行 fetch_ozon_data.py\n"

    # 7天趨勢
    week_ago = today - pd.Timedelta(days=7)
    week_data = df[df['date'] >= week_ago]

    report += f"""
【四、7天趨勢摘要】

"""

    # 計算每個 SKU 的7天價格變化
    for sku_id in df['sku_id'].unique():
        sku_data = df[df['sku_id'] == sku_id].sort_values('date')
        if len(sku_data) < 2:
            continue

        first_price = sku_data.iloc[0]['price_rub']
        last_price = sku_data.iloc[-1]['price_rub']
        first_reviews = sku_data.iloc[0]['review_count']
        last_reviews = sku_data.iloc[-1]['review_count']

        if first_price > 0:
            price_change = (last_price - first_price) / first_price * 100
            price_arrow = "↑" if price_change > 0 else ("↓" if price_change < 0 else "→")

            report += f"  {sku_data.iloc[-1]['sku_name'][:35]:<35} "
            report += f"價格 {price_arrow}{abs(price_change):.1f}% | "
            report += f"評價 +{last_reviews - first_reviews:.0f}\n"

    # 警報：價格變化超過5%
    report += f"""
【五、價格警報】（±5% 以上）

"""
    significant_changes = today_data[abs(today_data['price_change_pct']) >= 5].sort_values(
        'price_change_pct', ascending=False, key=abs
    )

    if len(significant_changes) > 0:
        for _, row in significant_changes.iterrows():
            arrow = "↑" if row['price_change_pct'] > 0 else "↓"
            report += f"  🚨 {row['sku_name'][:35]:<35} {arrow} {abs(row['price_change_pct']):.1f}%\n"
    else:
        report += "  ✅ 沒有顯著價格變化\n"

    report += f"""
================================================================================
報告生成時間：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
================================================================================
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"✅ 歷史報告已保存：{output_path}")
    print(report)
    return report


def create_history_charts(df, output_dir):
    """生成歷史追蹤圖表"""
    today = pd.Timestamp.today().normalize()
    week_ago = today - pd.Timedelta(days=7)

    # 只顯示7天數據
    df_week = df[df['date'] >= week_ago]

    if len(df_week) == 0:
        print("⚠️ 沒有足夠歷史數據生成圖表")
        return

    # 價格走勢圖
    fig, ax = plt.subplots(figsize=(14, 6))
    colors = plt.cm.tab10.colors

    for i, sku_id in enumerate(df_week['sku_id'].unique()):
        sku_data = df_week[df_week['sku_id'] == sku_id].sort_values('date')
        name = str(sku_data['sku_name'].iloc[0])[:25]
        ax.plot(sku_data['date'], sku_data['price_rub'],
                marker='o', label=name, linewidth=2, color=colors[i % 10])

    ax.set_xlabel('日期', fontsize=12)
    ax.set_ylabel('價格 (₽)', fontsize=12)
    ax.set_title(f'Ozon SKU 價格追蹤（近7天）', fontsize=14, fontweight='bold')
    ax.legend(loc='upper right', fontsize=8, ncol=2)
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    price_path = os.path.join(output_dir, 'history_price_trend.png')
    plt.savefig(price_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 價格走勢圖：{price_path}")

    # 評價走勢圖
    fig, ax = plt.subplots(figsize=(14, 6))
    for i, sku_id in enumerate(df_week['sku_id'].unique()):
        sku_data = df_week[df_week['sku_id'] == sku_id].sort_values('date')
        name = str(sku_data['sku_name'].iloc[0])[:25]
        ax.plot(sku_data['date'], sku_data['review_count'],
                marker='s', label=name, linewidth=2, color=colors[i % 10])

    ax.set_xlabel('日期', fontsize=12)
    ax.set_ylabel('評價數', fontsize=12)
    ax.set_title(f'Ozon SKU 評價追蹤（近7天）', fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=8, ncol=2)
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    review_path = os.path.join(output_dir, 'history_review_trend.png')
    plt.savefig(review_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 評價走勢圖：{review_path}")

    # 價格變化柱狀圖（今日 vs 昨日）
    today_data = df_week[df_week['date'] == today]
    if len(today_data) > 0:
        fig, ax = plt.subplots(figsize=(12, 6))
        names = [str(n)[:20] for n in today_data['sku_name']]
        changes = today_data['price_change_pct'].values
        colors_bar = ['green' if c < 0 else 'red' if c > 0 else 'gray' for c in changes]

        bars = ax.barh(names, changes, color=colors_bar, alpha=0.7)
        ax.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
        ax.set_xlabel('價格變化 (%)', fontsize=12)
        ax.set_title('今日價格變化', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')

        # 添加數值標籤
        for bar, change in zip(bars, changes):
            width = bar.get_width()
            ax.text(width + 0.1 if width >= 0 else width - 0.1,
                    bar.get_y() + bar.get_height()/2,
                    f'{change:+.1f}%', va='center', fontsize=9)

        plt.tight_layout()
        change_path = os.path.join(output_dir, 'price_change_today.png')
        plt.savefig(change_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✅ 價格變化圖：{change_path}")


if __name__ == "__main__":
    main()

