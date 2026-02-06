@echo off
chcp 65001 >nul
echo ========================================
echo    安全检测系统 - GUI可视化版本
echo ========================================
echo.
echo 正在启动GUI视频检测系统...
echo.
echo ========================================
echo.

cd /d "%~dp0"
python video_detection_gui.py

if errorlevel 1 (
    echo.
    echo 程序运行出错！
    echo 请检查:
    echo   1. Python是否已安装
    echo   2. 依赖包是否已安装 (pip install -r requirements.txt)
    echo   3. 模型文件是否存在于 models 目录
    echo.
    pause
) else (
    echo.
    echo 程序已正常退出
    pause
)
