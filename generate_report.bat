@echo off
chcp 65001 >nul
echo ===================================
echo   交易分心源监控工具 - 生成报告
echo ===================================
echo.

:: 检查是否有参数（指定日期）
if "%~1"=="" (
    echo 📊 正在生成今日报告...
    python "%~dp0report_generator.py"
) else (
    echo 📊 正在生成 %1 的报告...
    python "%~dp0report_generator.py" %1
)

echo.
pause
