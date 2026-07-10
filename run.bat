@echo off
REM OzonMonitor quick start (Windows)
REM Usage: double-click run.bat

chcp 65001 >nul

echo ========================================
echo OzonMonitor 快速啟動
echo ========================================
echo.
echo [1] 歷史追蹤模式（自動抓取 + 分析）
echo [2] 手動輸入今日數據
echo [3] 一鍵打開 Ozon 連結
echo [4] 簡潔模式分析（用 ozon_data.csv）
echo [5] 完整模式分析（用 ozon_data.csv）
echo [6] 安裝依賴套件
echo [7] 每日自動化設定
echo [0] 退出
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Python 未安裝，請先安裝 Python 3.8+
    echo    https://www.python.org/downloads/
    pause
    exit /b 1
)

set /p choice=請選擇:

if "%choice%"=="1" goto HISTORY
if "%choice%"=="2" goto MANUAL
if "%choice%"=="3" goto OPEN_LINKS
if "%choice%"=="4" goto SIMPLE
if "%choice%"=="5" goto FULL
if "%choice%"=="6" goto INSTALL
if "%choice%"=="7" goto DAILY
if "%choice%"=="0" exit /b 0

:HISTORY
pip show pandas >nul 2>&1
if errorlevel 1 (
    echo 安裝依賴套件中...
    pip install -r requirements.txt
    echo.
)
echo.
echo 抓取數據 + 生成報告...
python src\fetch_ozon_data.py
echo.
python src\process_ozon_data_v2.py --history
echo.
pause
goto END

:MANUAL
echo.
python src\manual_entry.py
echo.
pause
goto END

:OPEN_LINKS
call open_all_links.bat
goto END

:SIMPLE
echo.
python src\process_ozon_data_v2.py --csv ozon_data.csv --simple
echo.
pause
goto END

:FULL
echo.
python src\process_ozon_data_v2.py --csv ozon_data.csv
echo.
pause
goto END

:INSTALL
pip install -r requirements.txt
echo.
pause
goto END

:DAILY
call run_daily.bat
goto END

:END
echo ========================================
echo 完成！查看 output 資料夾
echo ========================================
pause