# OzonMonitor 快速啟動腳本 (PowerShell)
# 用法：在 PowerShell 中執行 .\run.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "OzonMonitor 快速分析腳本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 檢查 Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ 找到 Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ 找不到 Python，請先安裝 Python 3.8+" -ForegroundColor Red
    Write-Host "下載地址：https://www.python.org/downloads/" -ForegroundColor Yellow
    Read-Host "按 Enter 退出"
    exit 1
}

# 檢查依賴
try {
    $pandas = pip show pandas 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "📦 正在安裝依賴套件..." -ForegroundColor Yellow
        pip install -r requirements.txt
    } else {
        Write-Host "✅ 依賴套件已安裝" -ForegroundColor Green
    }
} catch {
    Write-Host "📦 正在安裝依賴套件..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

Write-Host ""
Write-Host "📊 正在運行分析腳本..." -ForegroundColor Cyan
Write-Host ""

python src\process_ozon_data_v2.py --csv data-collection-template.csv

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ 分析完成！查看 output 資料夾的結果" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Read-Host "按 Enter 退出"
