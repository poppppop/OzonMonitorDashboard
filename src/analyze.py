"""
OzonMonitor - 競品監控數據分析腳本
用途：讀取 CSV → 計算價格變化 + 評價增速 → 生成圖表 + 文字報告

使用方法：
1. 用 Market Ninja 抓數據，填入 data-collection-template.csv
2. 運行本腳本：python src/analyze.py
3. 輸出：分析報告（文字 + 圖表 PNG）

作者：OzonMonitorDashboard
日期：2026-07
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 無頭模式（不需要顯示窗口）
from datetime import datetime, timedelta
import os
import sys

# 設定中文字體（避免圖表中文顯示為方塊）
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 路徑設定
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output')
REPORT_DIR = os.path.join(os.path.dirname(__file__), '..', 'docs', 'reports')

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

def load_data(csv_file='data-collection-template.csv'):
    """讀取 CSV 數據"""
    filepath = os.path.join(DATA_DIR, csv_file)

    if not os.path.exists(filepath):
        print(f"❌ 找不到數據文件：{filepath}")
        print("請先把 Market Ninja 抓取的數據填入 data-collection-template.csv")
        sys.exit(1)

    df = pd.read_csv(filepath, comment='#')
    # 清理空行
    df = df.dropna(subset=['sku_id', 'date'])
    # 轉換日期格式
    df['date'] = pd.to_datetime(df['date'])
    # 轉換數值欄位
    numeric_cols = ['price_rub', 'original_price_rub', 'review_count', 'rating', 'seller_count']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    print(f"✅ 成功讀取 {len(df)} 筆記錄，共 {df['sku_id'].nunique()} 個 SKU")
    return df

def calculate_price_changes(df):
    """計算每個 SKU 的價格變化"""
    df = df.sort_values(['sku_id', 'date'])

    # 計算相對於前一天/第一天的價格變化
    df['price_change'] = df.groupby('sku_id')['price_rub'].diff()
    df['price_change_pct'] = df.groupby('sku_id')['price_rub'].pct_change() * 100

    # 計算相對於第一天（基準日）的總變化
    first_prices = df.groupby('sku_id')['price_rub'].first()
    df['price_vs_baseline'] = df.apply(
        lambda row: ((row['price_rub'] - first_prices[row['sku_id']]) / first_prices[row['sku_id']]) * 100
        if first_prices[row['sku_id']] > 0 else 0, axis=1
    )

    return df

def calculate_review_growth(df):
    """計算評價增速（銷量 proxy）"""
    df = df.sort_values(['sku_id', 'date'])

    # 計算相對於第一天（基準日）的評價總增長
    first_reviews = df.groupby('sku_id')['review_count'].first()
    df['review_growth'] = df.groupby('sku_id')['review_count'].diff()
    df['review_growth_total'] = df.apply(
        lambda row: row['review_count'] - first_reviews[row['sku_id']], axis=1
    )
    df['review_growth_pct'] = df.apply(
        lambda row: ((row['review_count'] - first_reviews[row['sku_id']]) / first_reviews[row['sku_id']]) * 100
        if first_reviews[row['sku_id']] > 0 else 0, axis=1
    )

    return df

def generate_summary_stats(df):
    """生成摘要統計"""
    stats = {}

    # 基本信息
    stats['total_skus'] = df['sku_id'].nunique()
    stats['date_range'] = f"{df['date'].min().strftime('%Y-%m-%d')} ~ {df['date'].max().strftime('%Y-%m-%d')}"
    stats['days_tracked'] = (df['date'].max() - df['date'].min()).days + 1

    # 最新數據
    latest = df.sort_values('date', ascending=False).groupby('sku_id').first().reset_index()
    stats['avg_price'] = latest['price_rub'].mean()
    stats['avg_reviews'] = latest['review_count'].mean()
    stats['avg_rating'] = latest['rating'].mean()

    # 價格變化
    price_changes = df.groupby('sku_id').agg({
        'price_rub': ['first', 'last', 'min', 'max'],
        'price_vs_baseline': 'max'
    })

    # 評價增速排行
    review_growth = df.sort_values('date').groupby('sku_id').agg({
        'review_count': ['first', 'last'],
        'review_growth_total': 'max'
    }).reset_index()
    review_growth.columns = ['sku_id', 'first_review', 'last_review', 'total_growth']
    review_growth['growth_pct'] = ((review_growth['last_review'] - review_growth['first_review']) /
                                    review_growth['first_review'] * 100).round(1)
    review_growth = review_growth.sort_values('growth_pct', ascending=False)

    stats['review_ranking'] = review_growth

    return stats, latest

def create_price_chart(df, output_path):
    """生成價格走勢圖"""
    fig, ax = plt.subplots(figsize=(12, 6))

    for sku_id in df['sku_id'].unique():
        sku_data = df[df['sku_id'] == sku_id].sort_values('date')
        sku_name = sku_data['sku_name'].iloc[0] if 'sku_name' in sku_data.columns else str(sku_id)
        # 截斷名稱避免過長
        sku_name = sku_name[:20] + '...' if len(str(sku_name)) > 20 else str(sku_name)
        ax.plot(sku_data['date'], sku_data['price_rub'], marker='o', label=sku_name, linewidth=2)

    ax.set_xlabel('日期', fontsize=12)
    ax.set_ylabel('價格 (₽)', fontsize=12)
    ax.set_title('Ozon 不鏽鋼水槽 — 價格走勢', fontsize=14, fontweight='bold')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(True, alpha=0.3)

    # 旋轉 x 軸標籤
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 價格走勢圖已保存：{output_path}")

def create_review_chart(df, output_path):
    """生成評價增速圖"""
    fig, ax = plt.subplots(figsize=(12, 6))

    # 計算每個 SKU 的評價增速百分比
    for sku_id in df['sku_id'].unique():
        sku_data = df[df['sku_id'] == sku_id].sort_values('date')
        sku_name = sku_data['sku_name'].iloc[0] if 'sku_name' in sku_data.columns else str(sku_id)
        sku_name = sku_name[:20] + '...' if len(str(sku_name)) > 20 else str(sku_name)

        # 計算相對增速（相對於第一天）
        first_review = sku_data['review_count'].iloc[0]
        if first_review > 0:
            growth = ((sku_data['review_count'] - first_review) / first_review) * 100
            ax.plot(sku_data['date'], growth, marker='s', label=sku_name, linewidth=2)

    ax.set_xlabel('日期', fontsize=12)
    ax.set_ylabel('評價增速 (%)', fontsize=12)
    ax.set_title('評價增速排行（銷量 Proxy）', fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)

    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 評價增速圖已保存：{output_path}")

def generate_text_report(stats, latest, days_tracked, output_path):
    """生成文字報告"""

    report = f"""
================================================================================
              Ozon 不鏽鋼水槽 競品監控報告
              {stats['date_range']}（共 {stats['days_tracked']} 天）
================================================================================

【一、數據概覽】

監控 SKU 數量：{stats['total_skus']} 個
平均價格：{stats['avg_price']:.0f} ₽（約 {stats['avg_price']/100*100:.0f} RMB）
平均評價數：{stats['avg_reviews']:.0f} 條
平均評分：{stats['avg_rating']:.1f} / 5.0

【二、評價增速排行】（評價增速 = 銷量 proxy，增速越高 = 賣得越好）

"""

    # 評價增速排行
    ranking = stats['review_ranking']
    for i, row in ranking.head(5).iterrows():
        report += f"  {len(ranking[ranking['growth_pct'] >= row['growth_pct']])}️⃣ "
        report += f"{row['sku_id']}：+{row['growth_pct']:.1f}%（"
        report += f"{row['first_review']:.0f} → {row['last_review']:.0f} 條）\n"

    report += f"""
【三、主要觀察】

"""

    # 動態生成觀察（根據數據）
    if len(ranking) > 0:
        top_sku = ranking.iloc[0]
        report += f"• 評價增速最高：SKU {top_sku['sku_id']}，{days_tracked} 天內評價增長 {top_sku['growth_pct']:.1f}%\n"

    # 價格觀察
    latest_sorted = latest.sort_values('price_vs_baseline', ascending=False)
    if 'price_vs_baseline' in latest_sorted.columns:
        most_volatile = latest_sorted.iloc[0]
        report += f"• 價格波動最大：{most_volatile['sku_name'][:20]}...，相對於基準日 {most_volatile['price_vs_baseline']:.1f}%\n"

    report += f"""
【四、市場洞察】

"""

    # 基於數據生成洞察
    avg_growth = ranking['growth_pct'].mean() if len(ranking) > 0 else 0

    if avg_growth > 10:
        report += "✅ 該類目目前景氣，評價普遍高速增長（可能是旺季或需求上升期）\n"
    elif avg_growth > 5:
        report += "📊 該類目穩定增長，評價增速中等，市場需求健康\n"
    else:
        report += "⚠️ 該類目評價增速放緩，建議觀望或尋找差異化切入點\n"

    # 價格戰觀察
    if 'price_vs_baseline' in latest.columns:
        max_price_drop = latest['price_vs_baseline'].min()
        if max_price_drop < -10:
            report += "⚠️  部分 SKU 價格已下跌超過 10%，注意價格戰風險\n"

    report += f"""
================================================================================
【五、關於 OzonMonitor】

我正在開發一個給中國 Ozon 賣家用的競品監控工具：
✅ 自動追蹤 SKU 價格、評價數量、評價增速
✅ 價格變動 ±5% 以上即時微信推送
✅ 熱門尺寸/類目趨勢分析

目前在內測階段，歡迎有興趣的賣家一起測試！
微信：XXXXXX

================================================================================
報告生成時間：{datetime.now().strftime('%Y-%m-%d %H:%M')}
數據基於 Ozon 公開頁面整理，僅供參考，不構成商業建議。
================================================================================
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"✅ 文字報告已保存：{output_path}")
    return report

def main():
    """主函數"""
    print("=" * 60)
    print("OzonMonitor 數據分析腳本")
    print("=" * 60)

    # 1. 讀取數據
    print("\n📊 步驟 1：讀取數據...")
    df = load_data()

    # 2. 計算價格變化
    print("\n💰 步驟 2：計算價格變化...")
    df = calculate_price_changes(df)

    # 3. 計算評價增速
    print("\n📈 步驟 3：計算評價增速...")
    df = calculate_review_growth(df)

    # 4. 生成統計
    print("\n📋 步驟 4：生成摘要統計...")
    stats, latest = generate_summary_stats(df)

    # 5. 生成圖表
    print("\n🖼️ 步驟 5：生成圖表...")
    price_chart_path = os.path.join(OUTPUT_DIR, 'price_trend.png')
    review_chart_path = os.path.join(OUTPUT_DIR, 'review_growth.png')
    create_price_chart(df, price_chart_path)
    create_review_chart(df, review_chart_path)

    # 6. 生成文字報告
    print("\n📝 步驟 6：生成文字報告...")
    report_path = os.path.join(REPORT_DIR, 'market_report.txt')
    report = generate_text_report(stats, latest, stats['days_tracked'], report_path)

    # 7. 保存處理後的數據
    processed_data_path = os.path.join(OUTPUT_DIR, 'processed_data.csv')
    df.to_csv(processed_data_path, index=False)
    print(f"✅ 處理後數據已保存：{processed_data_path}")

    print("\n" + "=" * 60)
    print("✅ 分析完成！")
    print("=" * 60)
    print(f"\n📁 輸出文件：")
    print(f"   • 價格走勢圖：{price_chart_path}")
    print(f"   • 評價增速圖：{review_chart_path}")
    print(f"   • 文字報告：{report_path}")
    print(f"   • 處理後數據：{processed_data_path}")

    # 打印報告摘要
    print("\n" + "-" * 60)
    print("報告摘要：")
    print("-" * 60)
    print(report[:1500] + "...")

if __name__ == '__main__':
    main()
