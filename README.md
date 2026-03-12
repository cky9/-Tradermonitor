# 交易分心源监控工具 📊

后台监控你的应用使用情况，识别交易时段的分心源，帮助提升交易专注力。

## 快速开始

### 1. 启动监控
双击 `start_monitor.bat`，或在终端运行：
```bash
python app_monitor.py      # 前台运行（可看日志）
pythonw app_monitor.py     # 后台运行（无窗口）
```

### 2. 正常工作 / 交易
监控会自动在后台记录你的应用使用情况。

### 3. 生成报告
双击 `generate_report.bat`，或：
```bash
python report_generator.py              # 今日报告
python report_generator.py 2026-03-12   # 指定日期
```
报告输出到 `reports/YYYY-MM-DD.md`。

### 4. 停止监控
双击 `stop_monitor.bat`。

---

## 报告包含什么？

| 模块 | 内容 |
|:---|:---|
| 全天概览 | 各应用使用时长排名、占比、切换次数 |
| 交易时段分析 | 专注时长 vs 分心时长、分心次数 |
| 分心源排名 | 交易时段内非交易应用的使用详情 |
| 分心时间线 | 每30分钟的分心频率和占比 |
| 改善建议 | 基于你的使用模式自动生成 |

---

## 配置说明

编辑 `config.py` 可自定义：

- **`TRADING_SESSIONS`** — 交易时段（默认 9:15-11:30, 13:00-15:00）
- **`TRADING_APPS`** — 交易相关应用进程名白名单
- **`TRADING_TITLE_KEYWORDS`** — 窗口标题中的交易关键词
- **`DISTRACTION_THRESHOLD_SECONDS`** — 分心时长阈值（默认 5 秒，低于此不计入）
- **`POLL_INTERVAL`** — 检测间隔（默认 1 秒）

---

## 文件结构

```
├── app_monitor.py         # 后台监控主脚本
├── report_generator.py    # 报告生成器
├── config.py              # 配置文件
├── requirements.txt       # Python 依赖
├── start_monitor.bat      # 一键启动
├── stop_monitor.bat       # 一键停止
├── generate_report.bat    # 一键生成报告
├── logs/                  # 每日 JSON 日志
│   └── 2026-03-12.json
└── reports/               # 每日 Markdown 报告
    └── 2026-03-12.md
```

## 数据隐私

所有数据仅保存在本地，不涉及任何网络传输。
