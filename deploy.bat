@echo off
echo ================================
echo 竞赛信息网页部署脚本
echo ================================
echo.

echo 请先在GitHub创建名为 competition-website 的仓库
echo 然后输入你的GitHub用户名：
set /p username="GitHub用户名: "

echo.
echo 正在添加远程仓库...
git remote add origin https://github.com/%username%/competition-website.git

echo.
echo 正在推送代码到GitHub...
git branch -M main
git push -u origin main

echo.
echo ================================
echo 部署完成！
echo ================================
echo.
echo 请按以下步骤启用GitHub Pages：
echo 1. 访问 https://github.com/%username%/competition-website
echo 2. 点击 Settings 标签
echo 3. 滚动到 Pages 部分
echo 4. 在 Source 下选择 "Deploy from a branch"
echo 5. 选择 "main" 分支
echo 6. 点击 Save
echo.
echo 几分钟后，你的网页将在以下地址可用：
echo https://%username%.github.io/competition-website/
echo.
pause