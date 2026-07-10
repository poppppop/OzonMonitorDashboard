-- OzonMonitorDashboard 數據模型
-- PostgreSQL 兼容

-- ============================================
-- 核心表：每日 SKU 快照（最重要的表）
-- ============================================
CREATE TABLE sku_daily_snapshots (
    id SERIAL PRIMARY KEY,
    sku_id VARCHAR(50) NOT NULL,          -- Ozon 商品 ID
    sku_name VARCHAR(255),                 -- 商品名稱（中文或俄語）
    sku_url VARCHAR(500),                  -- 商品頁面 URL
    category VARCHAR(100),                 -- 類目名稱
    brand VARCHAR(100),                    -- 品牌（如果能抓到）
    date DATE NOT NULL,                    -- 快照日期
    price DECIMAL(10,2),                   -- 當前價格（₽）
    original_price DECIMAL(10,2),          -- 標價（原價，用於計算折扣）
    discount_pct DECIMAL(5,2),             -- 折扣百分比
    review_count INT DEFAULT 0,            -- 評價總數
    rating DECIMAL(2,1),                   -- 平均評分（1.0-5.0）
    seller_count INT DEFAULT 1,            -- 該 SKU 的賣家數量
    seller_name VARCHAR(255),              -- 主要賣家名稱（如果有）
    in_stock BOOLEAN DEFAULT TRUE,         -- 是否在售
    created_at TIMESTAMP DEFAULT NOW(),

    -- 唯一約束：每個 SKU 每天只有一條記錄
    UNIQUE (sku_id, date)
);

-- 索引：加速常見查詢
CREATE INDEX idx_snapshots_sku_id ON sku_daily_snapshots(sku_id);
CREATE INDEX idx_snapshots_date ON sku_daily_snapshots(date);
CREATE INDEX idx_snapshots_category ON sku_daily_snapshots(category);


-- ============================================
-- 表：警報記錄
-- ============================================
CREATE TABLE price_alerts (
    id SERIAL PRIMARY KEY,
    sku_id VARCHAR(50) NOT NULL,
    sku_name VARCHAR(255),
    change_type VARCHAR(20) NOT NULL,      -- 'price_up' / 'price_down' / 'review_spike' / 'new_seller' / 'stock_change'
    threshold_pct DECIMAL(5,2),            -- 觸發閾值（如 5%）
    old_value DECIMAL(10,2),               -- 變動前的值
    new_value DECIMAL(10,2),               -- 變動後的值
    change_pct DECIMAL(6,2),               -- 變化百分比
    notified BOOLEAN DEFAULT FALSE,        -- 是否已推送
    notified_at TIMESTAMP,                 -- 推送時間
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_alerts_sku_id ON price_alerts(sku_id);
CREATE INDEX idx_alerts_created ON price_alerts(created_at);


-- ============================================
-- 表：用戶關注的 SKU 列表
-- ============================================
CREATE TABLE user_watched_skus (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(50),                   -- 用戶 ID（微信 openid 或 email）
    sku_id VARCHAR(50) NOT NULL,
    sku_name VARCHAR(255),
    sku_url VARCHAR(500),
    alert_threshold DECIMAL(5,2) DEFAULT 5.0,  -- 警報閾值（預設 5%）
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_watched_user ON user_watched_skus(user_id);


-- ============================================
-- 表：用戶訂閱
-- ============================================
CREATE TABLE user_subscriptions (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    plan VARCHAR(20) NOT NULL,             -- 'free' / 'basic' / 'pro' / 'team'
    status VARCHAR(20) NOT NULL,           -- 'active' / 'cancelled' / 'expired'
    max_skus INT,                          -- 最大監控 SKU 數
    alert_enabled BOOLEAN DEFAULT TRUE,    -- 是否開啟警報
    wechat_openid VARCHAR(100),            -- 微信 openid（用於推送）
    started_at DATE,
    expires_at DATE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_subs_user ON user_subscriptions(user_id);
CREATE INDEX idx_subs_status ON user_subscriptions(status);


-- ============================================
-- 表：類目配置
-- ============================================
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    ozon_category_id VARCHAR(50),
    name_cn VARCHAR(100),                  -- 中文名稱
    name_ru VARCHAR(100),                  -- 俄語名稱
    keyword VARCHAR(200),                  -- 搜索關鍵詞
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);


-- ============================================
-- 視圖：評價增速計算（7天滑動平均）
-- ============================================
CREATE VIEW v_review_growth AS
SELECT
    s.sku_id,
    s.sku_name,
    s.date,
    s.review_count,
    s.review_count - COALESCE(
        LAG(s.review_count, 7) OVER (PARTITION BY s.sku_id ORDER BY s.date),
        s.review_count
    ) AS review_growth_7d,
    ROUND(
        (s.review_count - COALESCE(
            LAG(s.review_count, 7) OVER (PARTITION BY s.sku_id ORDER BY s.date),
            s.review_count
        )) * 100.0 / NULLIF(COALESCE(
            LAG(s.review_count, 7) OVER (PARTITION BY s.sku_id ORDER BY s.date),
            s.review_count
        ), 0), 2
    ) AS review_growth_pct_7d
FROM sku_daily_snapshots s
WHERE s.date >= CURRENT_DATE - INTERVAL '30 days';


-- ============================================
-- 視圖：價格變動計算
-- ============================================
CREATE VIEW v_price_changes AS
SELECT
    s.sku_id,
    s.sku_name,
    s.date,
    s.price,
    s.price - COALESCE(
        LAG(s.price, 1) OVER (PARTITION BY s.sku_id ORDER BY s.date),
        s.price
    ) AS price_change,
    ROUND(
        (s.price - COALESCE(
            LAG(s.price, 1) OVER (PARTITION BY s.sku_id ORDER BY s.date),
            s.price
        )) * 100.0 / NULLIF(COALESCE(
            LAG(s.price, 1) OVER (PARTITION BY s.sku_id ORDER BY s.date),
            s.price
        ), 0), 2
    ) AS price_change_pct
FROM sku_daily_snapshots s
WHERE s.date >= CURRENT_DATE - INTERVAL '30 days';
