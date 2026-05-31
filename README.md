# MIMO Usage Monitor

小米 MIMO 平台 Token 用量监控工具，支持 CLI 查询和 Web 仪表盘两种方式。

![MIMO Usage Monitor](./screenshots/dashboard.png)

## 功能特性

### CLI 查询工具

- **实时用量查询** — 终端直接查看当月及套餐 Token 用量
- **进度条可视化** — 终端彩色进度条，直观展示使用百分比
- **阈值告警** — 可自定义告警阈值，用量超限时红色预警
- **JSON 输出** — 支持 `--json` 参数输出原始 JSON，便于脚本集成

### Web 仪表盘

- **环形图仪表盘** — 月份用量与套餐总量双环形图展示
- **每日用量趋势** — 当月 Token 每日使用量折线图
- **查询日志** — 最近 10 条查询记录，含模型、Token 数量、时间
- **剩余容量条** — 直观展示套餐剩余可用量
- **自动刷新** — 30 秒自动刷新，支持手动刷新按钮
- **暗色主题** — 现代化暗色 UI，护眼舒适

## 截图

| CLI 终端输出 | Web 仪表盘 |
|:---:|:---:|
| ![CLI](./screenshots/cli.png) | ![Dashboard](./screenshots/dashboard.png) |

## 快速开始

### 环境要求

- Python 3.7+
- Shell 版需要 `curl` 和 `jq`

### 1. 克隆项目

```bash
git clone https://github.com/zhangswings/Mimo-Usage-Monitor.git
cd Mimo-Usage-Monitor
```

### 2. 配置 Cookies

`.mimo_cookies` 文件包含你的登录凭证，已被 `.gitignore` 排除，**不会随代码上传到 Git**。首次运行任一工具时，会自动在项目根目录生成模板文件，按提示填入即可：

1. 浏览器打开 [https://platform.xiaomimimo.com](https://platform.xiaomimimo.com) 并登录
2. 打开 DevTools（F12）→ Application → Cookies
3. 复制所有 Cookie，粘贴到项目根目录的 `.mimo_cookies` 文件中（单行，分号分隔）

```bash
# 或手动创建
echo 'serviceToken=xxx; userId=xxx; api-platform_serviceToken=xxx; ...' > .mimo_cookies
```

> ⚠️ Cookie 过期后需重新获取并更新该文件。

### 3. CLI 使用

Python 版本（仅依赖标准库）：

```bash
python3 scripts/mimo_usage.py              # 彩色终端输出
python3 scripts/mimo_usage.py --json       # 原始 JSON
python3 scripts/mimo_usage.py --threshold 90  # 自定义告警阈值
```

Shell 版本：

```bash
chmod +x scripts/mimo_usage.sh
./scripts/mimo_usage.sh
./scripts/mimo_usage.sh --json
```

### 4. Web 仪表盘

```bash
python3 server.py
```

浏览器打开 `http://localhost:8787` 即可查看仪表盘。

## 使用说明

### CLI 工具

1. **基础查询** — 运行 `python3 scripts/mimo_usage.py` 查看当月用量、套餐总量、使用百分比
2. **自定义阈值** — `--threshold 90` 将告警阈值设为 90%（默认 80%）
3. **JSON 输出** — `--json` 输出原始 API 响应，可用于管道或脚本处理

### Web 仪表盘

1. **启动服务** — 运行 `python3 server.py`，访问 `http://localhost:8787`
2. **查看用量** — 页面加载后自动获取当月和套餐用量，环形图直观展示
3. **每日趋势** — 下方折线图展示当月每日 Token 消耗量
4. **查询日志** — 最近 10 条查询记录，含模型名称、Token 数量和查询时间
5. **自动刷新** — 默认 30 秒自动刷新，可通过复选框开关控制
6. **手动刷新** — 点击刷新按钮立即获取最新数据

## 技术栈

| 层级 | 技术 |
|---|---|
| CLI 工具 | Python 3（标准库） / Bash + curl + jq |
| Web 服务器 | Python 3 http.server |
| 前端 | 原生 HTML + CSS + JavaScript |
| 数据可视化 | SVG 环形图 + Canvas 折线图 |
| API | 小米 MIMO 平台 Token 用量 API |

## 项目结构

```
Mimo-Usage-Monitor/
├── scripts/
│   ├── mimo_usage.py    # Python CLI 查询工具
│   └── mimo_usage.sh    # Shell CLI 查询工具
├── server.py            # HTTP 服务器，代理 API 并提供仪表盘
├── index.html           # 仪表盘前端页面
├── screenshots/         # 项目截图（可选）
├── .mimo_cookies        # Cookie 配置（已 gitignore）
├── .gitignore
└── README.md
```

## 数据来源

所有数据来自**小米 MIMO 平台**（[platform.xiaomimimo.com](https://platform.xiaomimimo.com/console/plan-manage)），通过浏览器 Cookie 认证访问。

## 支持一下

如果这个项目对你有帮助，欢迎请作者喝杯咖啡 ☕

<p align="center">
  <img src="./screenshots/donate.png" width="260" alt="赞赏码">
</p>

<p align="center"><sub>微信扫一扫 · 谢谢你的支持 ❤️</sub></p>

## 许可证

MIT License

## 联系方式

- 项目地址：[https://github.com/zhangswings/Mimo-Usage-Monitor](https://github.com/zhangswings/Mimo-Usage-Monitor)
- 问题反馈：[https://github.com/zhangswings/Mimo-Usage-Monitor/issues](https://github.com/zhangswings/Mimo-Usage-Monitor/issues)
