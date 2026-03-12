@echo off
chcp 65001 >nul
echo ===================================
echo   交易分心源监控工具 - 停止
echo ===================================

if not exist "%~dp0monitor.pid" (
    echo.
    echo ⚠️  未找到运行中的监控进程
    pause
    exit /b 0
)

set /p PID=<"%~dp0monitor.pid"

echo.
echo 正在停止监控进程 (PID: %PID%)...
taskkill /PID %PID% /F >nul 2>&1

:: 清除 PID 文件
del "%~dp0monitor.pid" >nul 2>&1

echo ✅ 监控已停止
echo.
pause
