# 交易分心源监控工具 📊

> 后台监控应用使用情况，精准识别交易时段的分心源，用数据驱动交易专注力提升。

## ✨ 核心特性

- **无感后台监控** — 每秒检测前台活动窗口，零干扰运行
- **智能应用分类** — 自动区分交易类 vs 非交易类应用，支持窗口标题关键词匹配
- **交易时段感知** — 内置 A 股交易时段（上午盘 9:15-11:30 / 下午盘 13:00-15:00），周末自动跳过
- **详尽分析报告** — 一键生成 Markdown 格式的分心分析报告，含时间线、排名与改善建议
- **数据完全本地** — 所有数据仅存储在本地 JSON 文件，无任何网络传输

## 🚀 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 启动监控
双击 `start_monitor.bat`，或在终端运行：
```bash
python app_monitor.py      # 前台运行（可看日志）
pythonw app_monitor.py     # 后台运行（无窗口）
```

### 生成报告
双击 `generate_report.bat`，或：
```bash
python report_generator.py              # 今日报告
python report_generator.py 2026-03-12   # 指定日期
```
报告输出到 `reports/YYYY-MM-DD.md`。

### 停止监控
双击 `stop_monitor.bat`。

## 📊 报告内容

| 模块 | 内容 |
|:---|:---|
| 全天概览 | 各应用使用时长排名、占比、切换次数 |
| 交易时段分析 | 专注时长 vs 分心时长、分心次数 |
| 分心源排名 | 交易时段内非交易应用的使用详情 |
| 分心时间线 | 每30分钟的分心频率和占比 |
| 改善建议 | 基于使用模式自动生成的针对性建议 |

## ⚙️ 配置说明

编辑 `config.py` 可灵活自定义：

| 配置项 | 说明 | 默认值 |
|:---|:---|:---|
| `TRADING_SESSIONS` | 交易时段定义 | 上午 9:15-11:30, 下午 13:00-15:00 |
| `TRADING_APPS` | 交易类应用进程名白名单 | 同花顺/通达信/东方财富/大智慧等 |
| `TRADING_TITLE_KEYWORDS` | 窗口标题交易关键词 | 行情/K线/涨跌/交易等 |
| `DISTRACTION_THRESHOLD_SECONDS` | 分心时长阈值（秒） | 5 |
| `POLL_INTERVAL` | 检测轮询间隔（秒） | 1 |

## 📁 项目结构

```
├── app_monitor.py         # 后台监控主脚本
├── report_generator.py    # 报告生成器
├── config.py              # 配置文件
├── requirements.txt       # Python 依赖
├── start_monitor.bat      # 一键启动
├── stop_monitor.bat       # 一键停止
├── generate_report.bat    # 一键生成报告
├── logs/                  # 每日 JSON 日志（自动生成）
└── reports/               # 每日 Markdown 报告（自动生成）
```

## 🔧 技术栈

- **Python 3** — 核心运行环境
- **psutil** — 跨进程信息获取
- **pywin32** (win32gui / win32process) — Windows 前台窗口检测
- **JSON** — 轻量级本地数据存储

## 🔒 数据隐私

所有数据仅保存在本地 `logs/` 目录中，不涉及任何网络传输。
