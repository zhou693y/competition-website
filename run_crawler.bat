@echo off
chcp 65001 >nul
echo ========================================
echo 竞赛信息自动更新程序
echo ========================================
echo.

echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未找到Python环境，请先安装Python 3.7+
    pause
    exit /b 1
)

echo 正在检查依赖包...
pip show requests >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 错误：依赖包安装失败
        pause
        exit /b 1
    )
)

echo.
echo 开始运行竞赛信息爬虫...
echo ========================================
python competition_crawler.py

echo.
echo ========================================
echo 程序执行完成！
echo 请检查 competition_crawler.log 文件查看详细日志
echo ========================================
pause