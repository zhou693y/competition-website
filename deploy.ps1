# 竞赛信息爬虫网站 - 一键部署脚本
Write-Host "========================================" -ForegroundColor Green
Write-Host "竞赛信息爬虫网站 - 一键部署脚本" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# 检查Git是否安装
Write-Host "正在检查Git状态..." -ForegroundColor Yellow
try {
    $gitVersion = git --version
    Write-Host "Git已安装: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "错误: 未安装Git，请先安装Git" -ForegroundColor Red
    Write-Host "下载地址: https://git-scm.com/download/win" -ForegroundColor Yellow
    Read-Host "按Enter键退出"
    exit 1
}

Write-Host ""

# 初始化Git仓库
Write-Host "正在初始化Git仓库..." -ForegroundColor Yellow
if (-not (Test-Path ".git")) {
    git init
    Write-Host "Git仓库初始化完成" -ForegroundColor Green
} else {
    Write-Host "Git仓库已存在" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "请按照以下步骤完成部署:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "1. 在GitHub上创建一个新的仓库" -ForegroundColor White
Write-Host "   - 仓库名建议: competition-website" -ForegroundColor Gray
Write-Host "   - 设置为Public（公开）" -ForegroundColor Gray
Write-Host "   - 不要勾选'Add a README file'" -ForegroundColor Gray
Write-Host ""
Write-Host "2. 创建完成后，复制仓库的HTTPS地址" -ForegroundColor White
Write-Host "   格式如: https://github.com/你的用户名/competition-website.git" -ForegroundColor Gray
Write-Host ""

# 获取仓库地址
do {
    $repoUrl = Read-Host "请粘贴GitHub仓库地址"
    if ([string]::IsNullOrWhiteSpace($repoUrl)) {
        Write-Host "错误: 仓库地址不能为空，请重新输入" -ForegroundColor Red
    }
} while ([string]::IsNullOrWhiteSpace($repoUrl))

Write-Host ""

# 配置远程仓库
Write-Host "正在配置远程仓库..." -ForegroundColor Yellow
try {
    git remote remove origin 2>$null
} catch {
    # 忽略错误，可能没有origin
}

git remote add origin $repoUrl

# 添加文件到Git
Write-Host "正在添加文件到Git..." -ForegroundColor Yellow
git add .

# 提交更改
Write-Host "正在提交更改..." -ForegroundColor Yellow
git commit -m "Initial commit: Competition website deployment"

# 推送到GitHub
Write-Host "正在推送到GitHub..." -ForegroundColor Yellow
git branch -M main

try {
    git push -u origin main
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "部署完成！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "接下来请在GitHub仓库中:" -ForegroundColor Cyan
    Write-Host "1. 进入仓库页面" -ForegroundColor White
    Write-Host "2. 点击 Settings 标签" -ForegroundColor White
    Write-Host "3. 在左侧菜单找到 Pages" -ForegroundColor White
    Write-Host "4. Source 选择 'GitHub Actions'" -ForegroundColor White
    Write-Host "5. 等待几分钟后，您的网站将在以下地址可用:" -ForegroundColor White
    Write-Host ""
    Write-Host "   https://你的用户名.github.io/仓库名" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "网站将每天自动更新竞赛信息！" -ForegroundColor Green
} catch {
    Write-Host ""
    Write-Host "推送失败！可能的原因:" -ForegroundColor Red
    Write-Host "1. 网络连接问题" -ForegroundColor Yellow
    Write-Host "2. 仓库地址错误" -ForegroundColor Yellow
    Write-Host "3. 需要GitHub身份验证" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "请检查以上问题后重新运行脚本" -ForegroundColor Red
}

Write-Host ""
Read-Host "按Enter键退出"