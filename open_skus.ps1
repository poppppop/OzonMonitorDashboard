# OzonMonitor — 一鍵打開 4 個監控 SKU（Market Ninja 用）
# 用法：雙擊 open_skus.bat，或在 PowerShell 執行 .\open_skus.ps1

$ErrorActionPreference = "SilentlyContinue"

$Skus = @(
    @{
        Name = "Hoffger 6045 Satin (60x45)"
        Id   = "1582926418"
        Url  = "https://www.ozon.ru/product/moyka-dlya-kuhni-hoffger-6045-satin-stal-satin-nerzhaveyushchaya-stal-vreznoy-montazh-1582926418/"
    },
    @{
        Name = "Zeka 50x50 PVD 金色"
        Id   = "2772285088"
        Url  = "https://www.ozon.ru/product/moyka-dlya-kuhni-zeka-50x50-sm-zolotoy-nerzhaveyushchaya-stal-sus-304-pokrytie-soty-pvd-2772285088/"
    },
    @{
        Name = "Zeka 60x50 PVD 黑色套裝"
        Id   = "2633900528"
        Url  = "https://www.ozon.ru/product/kuhonnaya-moyka-zeka-60-50-sm-chernyy-nerzhaveyushchaya-stal-sus-soty-pvd-polnyy-komplekt-2633900528/"
    },
    @{
        Name = "Gerhome 60x45 抽拉龍頭"
        Id   = "2563839826"
        Url  = "https://www.ozon.ru/product/rakovina-dlya-kuhni-iz-nerzhaveyushchey-stali-60x45-sm-gerhome-kuhonnaya-moyka-s-vydvizhnoy-2563839826/"
    }
)

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  OzonMonitor — 打開 4 個商品頁" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

for ($i = 0; $i -lt $Skus.Count; $i++) {
    Write-Host ("  Tab {0}: {1}" -f ($i + 1), $Skus[$i].Name) -ForegroundColor White
}
Write-Host ""

# 優先用 Chrome（Market Ninja 裝在這裡）
$ChromePaths = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LocalAppData\Google\Chrome\Application\chrome.exe"
)

$EdgePath = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$Browser = $null
$BrowserName = ""

foreach ($path in $ChromePaths) {
    if (Test-Path $path) {
        $Browser = $path
        $BrowserName = "Chrome"
        break
    }
}
if (-not $Browser -and (Test-Path $EdgePath)) {
    $Browser = $EdgePath
    $BrowserName = "Edge"
}

$urls = $Skus | ForEach-Object { $_.Url }

if ($Browser) {
    # 一個視窗開 4 個分頁
    $args = @("--new-window") + $urls
    Start-Process -FilePath $Browser -ArgumentList $args
    Write-Host "已用 $BrowserName 打開 4 個分頁" -ForegroundColor Green
} else {
    foreach ($url in $urls) {
        Start-Process $url
        Start-Sleep -Milliseconds 300
    }
    Write-Host "已用預設瀏覽器打開（建議用裝了 Market Ninja 的 Chrome）" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "----------------------------------------" -ForegroundColor DarkGray
Write-Host " Market Ninja 最快流程（約 10 分鐘）" -ForegroundColor Yellow
Write-Host "----------------------------------------" -ForegroundColor DarkGray
Write-Host ""
Write-Host "  1. 等 4 個 Ozon 頁面載入完成"
Write-Host "  2. 從 Tab 1 開始：點 Market Ninja → 導出 CSV"
Write-Host "  3. Ctrl+Tab 切到下一頁，重複 4 次"
Write-Host "  4. 把 4 個 CSV 都丟進：E:\OzonMonitorDashboard\CSV\"
Write-Host "  5. 回來雙擊 run.bat 或執行："
Write-Host "       python src\import_market_ninja.py"
Write-Host "       python src\process_ozon_data_v2.py --csv ozon_data.csv"
Write-Host ""
Write-Host "  提示：Market Ninja 無法自動連抓 4 頁，但分頁已開好，"
Write-Host "        你只需每頁點 1 次導出，不用搜尋、不用複製連結。"
Write-Host ""
Write-Host "----------------------------------------" -ForegroundColor DarkGray
Write-Host ""

Read-Host "按 Enter 關閉"