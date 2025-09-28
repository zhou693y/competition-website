# 竞赛信息爬虫网站

一个自动爬取和展示竞赛信息的网站，帮助用户及时了解各类竞赛的报名时间和详情。

## 功能特点

- 🔍 **智能爬取**: 自动从多个竞赛网站爬取最新信息
- 📅 **时间识别**: 智能识别和解析竞赛报名时间
- 🎯 **精准匹配**: 基于关键词智能筛选相关竞赛
- 📱 **响应式设计**: 支持PC和移动端访问
- 🔄 **实时更新**: 定期更新竞赛信息

## 在线访问

🌐 **网站地址**: [即将提供]

## 本地运行

如果您想在本地运行此项目：

### 环境要求
- Python 3.7+
- 网络连接

### 安装步骤

1. 克隆项目
```bash
git clone [项目地址]
cd competition-website
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 运行爬虫
```bash
python competition_crawler.py
```

4. 启动本地服务器
```bash
python -m http.server 8000
```

5. 访问网站
打开浏览器访问 `http://localhost:8000`

## 项目结构

```
competition-website/
├── index.html              # 主页面
├── competition_crawler.py   # 爬虫主程序
├── time_parser.py          # 时间解析模块
├── html_updater.py         # HTML更新模块
├── requirements.txt        # 依赖包列表
├── run_crawler.bat         # Windows运行脚本
└── README.md              # 项目说明
```

## 支持的竞赛网站

- 中国大学生在线竞赛平台
- 各大高校官网竞赛信息
- 学科竞赛网站
- 创新创业竞赛平台

## 技术栈

- **后端**: Python, Requests, BeautifulSoup
- **前端**: HTML, CSS, JavaScript
- **数据处理**: 正则表达式, 自然语言处理

## 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 许可证

MIT License