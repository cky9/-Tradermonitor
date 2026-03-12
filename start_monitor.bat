@echo off
chcp 65001 >nul
echo ===================================
echo   交易分心源监控工具 - 启动
echo ===================================

:: 检查是否已在运行
if exist "%~dp0monitor.pid" (
    set /p PID=<"%~dp0monitor.pid"
    tasklist /FI "PID eq %PID%" 2>nul | find /I "%PID%" >nul
    if not errorlevel 1 (
        echo.
        echo ⚠️  监控已在运行中 (PID: %PID%)
        echo    如需重启，请先运行 stop_monitor.bat
        pause
        exit /b 1
    )
)

:: 检查 Python 环境
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

:: 安装依赖
echo.
echo 📦 检查依赖...
pip install -q pywin32 psutil 2>nul

:: 启动后台监控
echo.
echo 🚀 正在启动后台监控...
start /b pythonw "%~dp0app_monitor.py"

timeout /t 2 /nobreak >nul

:: 验证启动成功
if exist "%~dp0monitor.pid" (
    set /p PID=<"%~dp0monitor.pid"
    echo ✅ 监控已启动! (PID: %PID%)
    echo    日志目录: %~dp0logs\
    echo    停止监控: 运行 stop_monitor.bat
    echo    生成报告: 运行 generate_report.bat
) else (
    echo ❌ 启动失败，请尝试前台运行查看错误:
    echo    python "%~dp0app_monitor.py"
)

echo.
pause
