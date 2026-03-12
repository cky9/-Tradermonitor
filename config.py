# -*- coding: utf-8 -*-
"""
交易分心源监控工具 - 配置文件
"""

import os

# ========== 路径配置 ==========
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

# ========== 监控配置 ==========
# 轮询间隔（秒）
POLL_INTERVAL = 1.0

# PID 文件路径（用于停止监控）
PID_FILE = os.path.join(BASE_DIR, "monitor.pid")

# ========== 交易时段配置 ==========
# 格式: (小时, 分钟)
TRADING_SESSIONS = [
    {"name": "上午盘", "start": (9, 15), "end": (11, 30)},
    {"name": "下午盘", "start": (13, 0), "end": (15, 0)},
]

# ========== 应用分类配置 ==========
# 交易相关应用（进程名，不区分大小写）
TRADING_APPS = [
    # 同花顺
    "hexin",
    "tdxw",
    "thswindow",
    # 通达信
    "tdx",
    "new_tdx",
    # 东方财富
    "eastmoney",
    "emchina",
    "em_",
    # 大智慧
    "dzh",
    "superstockv",
    # Wind
    "wind",
    "windfinancial",
    # 其他券商客户端常见关键词
    "ht_client",  # 华泰
    "guotai",  # 国泰君安
    "citics",  # 中信
    "zszq",  # 招商
    "haitong",  # 海通
    "gtja",  # 国泰君安
]

# 交易相关窗口标题关键词（用于浏览器等通用应用的细分）
TRADING_TITLE_KEYWORDS = [
    "同花顺", "通达信", "东方财富", "大智慧", "wind",
    "行情", "K线", "分时", "涨跌", "股票",
    "交易", "委托", "买入", "卖出", "持仓",
    "基金", "期货", "期权",
    "雪球", "集思录", "淘股吧",
    "stocke", "trading", "finance", "market",
    "富途", "老虎证券", "盈透",
]

# 忽略的窗口标题（系统级别窗口，不记录）
IGNORED_TITLES = [
    "Program Manager",
    "Windows Default Lock Screen",
    "",
]

# 忽略的进程名
IGNORED_PROCESSES = [
    "searchui.exe",
    "shellexperiencehost.exe",
    "lockapp.exe",
    "systemsettings.exe",
]

# ========== 报告配置 ==========
# 分心统计时间粒度（分钟）
REPORT_TIME_BUCKET_MINUTES = 30

# 分心持续时间阈值（秒），低于此值不计入分心（可能只是快速切换查看）
DISTRACTION_THRESHOLD_SECONDS = 5
