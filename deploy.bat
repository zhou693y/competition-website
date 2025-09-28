@echo off
chcp 65001 >nul
echo ========================================
echo 竞赛信息爬虫网站 - 一键部署脚本
echo ========================================
echo.

echo 正在检查Git状态...
where git >nul 2>&1
if errorlevel 1 (
    echo 错误: 未安装Git，请先安装Git
    echo 下载地址: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo Git已安装，版本信息:
git --version

echo.
echo 正在初始化Git仓库...
if not exist .git (
    git init
    echo Git仓库初始化完成
) else (
    echo Git仓库已存在
)

echo.
echo ========================================
echo 请按照以下步骤完成部署:
echo ========================================
echo 1. 在GitHub上创建一个新的仓库
echo    - 仓库名建议: competition-website
echo    - 设置为Public（公开）
echo    - 不要勾选"Add a README file"
echo.
echo 2. 创建完成后，复制仓库的HTTPS地址
echo    格式如: https://github.com/你的用户名/competition-website.git
echo.
set /p repo_url="请粘贴GitHub仓库地址: "

if "%repo_url%"=="" (
    echo 错误: 仓库地址不能为空
    pause
    exit /b 1
)

echo.
echo 正在配置远程仓库...
git remote remove origin >nul 2>&1
git remote add origin "%repo_url%"

echo 正在添加文件到Git...
git add .

echo 正在提交更改...
git commit -m "Initial commit: Competition website deployment"

echo 正在推送到GitHub...
git branch -M main
git push -u origin main

if errorlevel 1 (
    echo.
    echo 推送失败！可能的原因:
    echo 1. 网络连接问题
    echo 2. 仓库地址错误
    echo 3. 需要GitHub身份验证
    echo.
    echo 请检查以上问题后重新运行脚本
    pause
    exit /b 1
)

echo.
echo ========================================
echo 部署完成！
echo ========================================
echo.
echo 接下来请在GitHub仓库中:
echo 1. 进入仓库页面
echo 2. 点击 Settings 标签
echo 3. 在左侧菜单找到 Pages
echo 4. Source 选择 "GitHub Actions"
echo 5. 等待几分钟后，您的网站将在以下地址可用:
echo.
echo    https://你的用户名.github.io/仓库名
echo.
echo 网站将每天自动更新竞赛信息！
echo.
pause