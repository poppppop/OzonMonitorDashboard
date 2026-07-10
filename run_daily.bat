@echo off
chcp 65001 >nul
echo ================================================
echo    OzonMonitor 每日自動化
echo ================================================
echo.
echo [1] 立即抓取數據 + 生成報告
echo [2] 只抓取數據
echo [3] 只生成報告（使用歷史數據）
echo [4] 設定每日排程（每天早上 9:00 自動運行）
echo [5] 移除每日排程
echo [6] 查看歷史數據
echo [0] 退出
echo.
set /p choice=請選擇:

if "%choice%"=="1" goto FETCH_AND_REPORT
if "%choice%"=="2" goto FETCH_ONLY
if "%choice%"=="3" goto REPORT_ONLY
if "%choice%"=="4" goto SETUP_SCHEDULE
if "%choice%"=="5" goto REMOVE_SCHEDULE
if "%choice%"=="6" goto VIEW_HISTORY
if "%choice%"=="0" goto END

:FETCH_AND_REPORT
echo.
echo 正在抓取數據...
python "%~dp0src\fetch_ozon_data.py"
if errorlevel 1 (
    echo.
    echo 抓取失敗，請檢查網路連線
    pause
    goto END
)
echo.
echo 正在生成報告...
python "%~dp0src\process_ozon_data_v2.py" --history
echo.
echo 完成！
pause
goto END

:FETCH_ONLY
echo.
echo 正在抓取數據...
python "%~dp0src\fetch_ozon_data.py"
if errorlevel 1 (
    echo.
    echo 抓取失敗，請檢查網路連線
)
echo.
pause
goto END

:REPORT_ONLY
echo.
echo 正在生成報告...
python "%~dp0src\process_ozon_data_v2.py" --history
echo.
pause
goto END

:SETUP_SCHEDULE
echo.
echo 正在設定每日排程（每天早上 9:00）...
schtasks /create /tn "OzonMonitor 每日抓取" /tr "\"%python_full_path%\" \"%~dp0src\fetch_ozon_data.py\"" /sc daily /st 09:00 /f
if errorlevel 1 (
    echo.
    echo 排程設定失敗！可能是因為沒有管理員權限。
    echo 請以系統管理員身份運行此腳本。
    echo.
    echo 替代方案：手動在 Windows 工作排程器建立
    echo   動作：python E:\OzonMonitorDashboard\src\fetch_ozon_data.py
) else (
    echo.
    echo ✅ 排程設定成功！
    echo   任務名稱：OzonMonitor 每日抓取
    echo   運行時間：每天早上 9:00
)
echo.
pause
goto END

:REMOVE_SCHEDULE
echo.
schtasks /delete /tn "OzonMonitor 每日抓取" /f
if errorlevel 1 (
    echo 排程不存在或無法刪除
) else (
    echo ✅ 排程已移除
)
echo.
pause
goto END

:VIEW_HISTORY
echo.
if exist "%~dp0data\sku_history.csv" (
    echo 歷史數據概覽：
    echo.
    python -c "import pandas as pd; df=pd.read_csv(r'%~dp0data\sku_history.csv'); print(f'總記錄數：{len(df)}'); print(f'SKU 數量：{df.sku_id.nunique()}'); print(f'日期範圍：{df.date.min()} ~ {df.date.max()}')"
    echo.
    echo 最近記錄：
    python -c "import pandas as pd; df=pd.read_csv(r'%~dp0data\sku_history.csv'); print(df[['date','sku_id','price_rub','review_count']].tail(10).to_string(index=False))"
) else (
    echo 還沒有歷史數據，請先運行抓取功能
)
echo.
pause
goto END

:END
