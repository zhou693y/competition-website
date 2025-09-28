# 🚀 竞赛信息网站部署指南（小白版）

## 📋 准备工作

### 1. 安装Git
- 下载地址：https://git-scm.com/download/win
- 安装时选择默认选项即可
- 安装完成后重启电脑

### 2. 注册GitHub账号
- 访问：https://github.com
- 点击"Sign up"注册账号
- 验证邮箱

## 🎯 部署步骤

### 第一步：创建GitHub仓库

1. **登录GitHub**
2. **点击右上角的"+"号 → "New repository"**
3. **填写仓库信息：**
   - Repository name: `competition-website`
   - Description: `竞赛信息爬虫网站`
   - 选择 **Public**（公开）
   - **不要勾选** "Add a README file"
4. **点击"Create repository"**
5. **复制仓库地址**（类似：`https://github.com/你的用户名/competition-website.git`）

### 第二步：上传代码

打开PowerShell（在项目文件夹右键 → "在终端中打开"），然后**逐行**执行以下命令：

```bash
# 1. 初始化Git仓库
git init

# 2. 添加所有文件
git add .

# 3. 提交代码
git commit -m "Initial commit: Competition website deployment"

# 4. 设置主分支
git branch -M main

# 5. 添加远程仓库（替换成你的仓库地址）
git remote add origin https://github.com/你的用户名/competition-website.git

# 6. 推送代码
git push -u origin main
```

### 第三步：启用GitHub Pages

1. **进入你的GitHub仓库页面**
2. **点击"Settings"标签**
3. **在左侧菜单找到"Pages"**
4. **在"Source"下选择"GitHub Actions"**
5. **点击"Save"**

### 第四步：等待部署完成

- 等待3-5分钟
- 你的网站将在以下地址可用：`https://你的用户名.github.io/competition-website`

## 🔧 如果遇到问题

### 问题1：PowerShell脚本无法运行
**解决方案：**
```powershell
# 临时允许脚本执行
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 然后运行脚本
.\deploy.ps1
```

### 问题2：Git推送失败
**可能原因：**
- 网络连接问题
- 仓库地址错误
- 需要GitHub身份验证

**解决方案：**
1. 检查网络连接
2. 确认仓库地址正确
3. 如果需要身份验证，按照GitHub提示操作

### 问题3：网站无法访问
**解决方案：**
1. 等待更长时间（最多10分钟）
2. 检查GitHub Actions是否运行成功
3. 确认Pages设置正确

## 🎉 成功标志

当你看到以下内容时，说明部署成功：
- GitHub仓库中有你的代码
- Actions标签页显示绿色的✅
- 可以通过网址访问你的网站

## 📱 网站特性

部署成功后，你的网站将具备：
- 📱 响应式设计（支持手机、平板、电脑）
- 🔄 每天自动更新竞赛信息
- 🎯 智能筛选相关竞赛
- 📊 实时统计数据
- 🔍 搜索功能

## 🔗 分享你的网站

网站地址格式：
```
https://你的用户名.github.io/competition-website
```

你可以把这个链接分享给任何人！

---

**需要帮助？** 如果遇到问题，可以：
1. 检查每一步是否正确执行
2. 查看GitHub仓库的Actions页面
3. 等待更长时间让部署完成