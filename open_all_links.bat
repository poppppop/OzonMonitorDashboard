@echo off
chcp 65001 >nul
echo ================================================
echo    OzonMonitor - 一鍵打開所有監控連結
echo ================================================
echo.
echo 準備打開 8 個 Ozon 商品頁...
echo 請記錄每個商品的價格和評價數
echo.
pause

echo 正在打開連結...
start "" "https://www.ozon.ru/product/moyka-dlya-kuhni-hoffger-6045-satin-stal-satin-nerzhaveyushchaya-stal-vreznoy-montazh-1582926418/"
timeout /t 2 /nobreak >nul
start "" "https://www.ozon.ru/product/moyka-dlya-kuhni-zeka-50x50-sm-zolotoy-nerzhaveyushchaya-stal-sus-304-pokrytie-soty-pvd-2772285088/"
timeout /t 2 /nobreak >nul
start "" "https://www.ozon.ru/product/moyka-dlya-kuhni-hoffger-6050-satin-stal-satin-60x50-sm-nerzhaveyushchaya-stal-vreznoy-montazh-1575180431/"
timeout /t 2 /nobreak >nul
start "" "https://www.ozon.ru/product/rakovina-dlya-kuhni-iz-nerzhaveyushchey-stali-60x45-sm-gerhome-kuhonnaya-moyka-s-vydvizhnoy-2563839826/"
timeout /t 2 /nobreak >nul
start "" "https://www.ozon.ru/product/moyka-dlya-kuhni-hoffger-5045-satin-stal-satin-50x45-nerzhaveyushchaya-stal-vreznoy-montazh-1574851567/"
timeout /t 2 /nobreak >nul
start "" "https://www.ozon.ru/product/kuhonnaya-moyka-zeka-60-50-sm-chernyy-nerzhaveyushchaya-stal-sus-soty-pvd-polnyy-komplekt-2633900528/"
timeout /t 2 /nobreak >nul
start "" "https://www.ozon.ru/product/moyka-dlya-kuhni-nerzhaveyushchaya-2-chashi-s-avtomaticheskim-klapanom-0604-4573747269/"
timeout /t 2 /nobreak >nul
start "" "https://www.ozon.ru/product/moyka-dlya-kuhni-zeka-th-70-50-sm-zoloto-nerzhaveyushchaya-stal-sus-304-soty-pvd-polnyy-komplekt-3558200862/"

echo.
echo ================================================
echo 已打開所有連結！
echo.
echo 請記錄每個商品的：
echo   1. 現價 (price_rub)
echo   2. 評價數 (review_count)
echo   3. 評分 (rating)
echo.
echo 然後粘貼到 data\sku_history.csv
echo 或運行 python src\manual_entry.py 輸入數據
echo ================================================
pause
