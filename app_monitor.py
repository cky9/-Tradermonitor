# -*- coding: utf-8 -*-
"""
交易分心源监控工具 - 后台窗口监控主脚本

功能：
- 每秒检测当前前台活动窗口
- 记录应用名称、窗口标题、使用时长
- 自动标记是否处于交易时段
- 数据存储到本地 JSON 文件

使用方式：
  python app_monitor.py          # 前台运行（可看到日志输出）
  pythonw app_monitor.py         # 后台运行（无窗口）
"""

import json
import os
import signal
import sys
import time
from datetime import datetime, date

import psutil
import win32gui
import win32process

import config


class AppMonitor:
    """前台窗口监控器"""

    def __init__(self):
        self.running = True
        self.current_record = None
        self.records = []
        self.today = date.today().isoformat()
        self.log_file = os.path.join(config.LOG_DIR, f"{self.today}.json")

        # 确保日志目录存在
        os.makedirs(config.LOG_DIR, exist_ok=True)

        # 加载已有的当天日志（支持中途重启）
        self._load_existing_records()

        # 注册信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        # 写入 PID 文件
        self._write_pid()

    def _write_pid(self):
        """写入当前进程 PID 到文件"""
        with open(config.PID_FILE, "w") as f:
            f.write(str(os.getpid()))

    def _remove_pid(self):
        """移除 PID 文件"""
        if os.path.exists(config.PID_FILE):
            os.remove(config.PID_FILE)

    def _signal_handler(self, signum, frame):
        """优雅退出"""
        self.running = False

    def _load_existing_records(self):
        """加载已有的当天日志"""
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, "r", encoding="utf-8") as f:
                    self.records = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.records = []

    def _save_records(self):
        """保存记录到 JSON 文件"""
        with open(self.log_file, "w", encoding="utf-8") as f:
            json.dump(self.records, f, ensure_ascii=False, indent=2)

    def _get_foreground_window_info(self):
        """获取当前前台窗口信息"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return None, None

            # 获取窗口标题
            title = win32gui.GetWindowText(hwnd)

            # 过滤忽略的标题
            if title in config.IGNORED_TITLES:
                return None, None

            # 获取进程 ID
            _, pid = win32process.GetWindowThreadProcessId(hwnd)

            # 获取进程名
            try:
                process = psutil.Process(pid)
                app_name = process.name()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                app_name = "unknown"

            # 过滤忽略的进程
            if app_name.lower() in [p.lower() for p in config.IGNORED_PROCESSES]:
                return None, None

            return app_name, title

        except Exception:
            return None, None

    def _is_trading_hours(self, dt=None):
        """判断是否在交易时段"""
        if dt is None:
            dt = datetime.now()

        current_time = (dt.hour, dt.minute)
        weekday = dt.weekday()

        # 周末不是交易时段
        if weekday >= 5:
            return False, None

        for session in config.TRADING_SESSIONS:
            if session["start"] <= current_time <= session["end"]:
                return True, session["name"]

        return False, None

    def _is_trading_related(self, app_name, title):
        """判断是否为交易相关应用"""
        app_lower = app_name.lower()

        # 检查进程名
        for trading_app in config.TRADING_APPS:
            if trading_app.lower() in app_lower:
                return True

        # 检查窗口标题关键词
        title_lower = title.lower()
        for keyword in config.TRADING_TITLE_KEYWORDS:
            if keyword.lower() in title_lower:
                return True

        return False

    def _finalize_record(self):
        """结束当前记录，计算时长并保存"""
        if self.current_record is None:
            return

        end_time = datetime.now()
        start_time = datetime.fromisoformat(self.current_record["start_time"])
        duration = (end_time - start_time).total_seconds()

        self.current_record["end_time"] = end_time.isoformat()
        self.current_record["duration_seconds"] = round(duration, 1)

        self.records.append(self.current_record)
        self.current_record = None

    def _start_new_record(self, app_name, title):
        """开始一条新的记录"""
        now = datetime.now()
        is_trading, session_name = self._is_trading_hours(now)
        is_trading_app = self._is_trading_related(app_name, title)

        self.current_record = {
            "start_time": now.isoformat(),
            "end_time": None,
            "app_name": app_name,
            "window_title": title,
            "is_trading_hours": is_trading,
            "trading_session": session_name,
            "is_trading_related": is_trading_app,
            "duration_seconds": 0,
        }

    def run(self):
        """主运行循环"""
        self._log("🚀 监控已启动")
        self._log(f"📁 日志文件: {self.log_file}")
        self._log(f"🕐 轮询间隔: {config.POLL_INTERVAL}s")
        self._log("按 Ctrl+C 停止监控\n")

        save_counter = 0

        try:
            while self.running:
                # 检查是否跨天
                today = date.today().isoformat()
                if today != self.today:
                    self._finalize_record()
                    self._save_records()
                    self.today = today
                    self.log_file = os.path.join(config.LOG_DIR, f"{self.today}.json")
                    self.records = []
                    self._log(f"\n📅 新的一天: {self.today}")

                # 获取前台窗口
                app_name, title = self._get_foreground_window_info()

                if app_name is not None:
                    # 检查是否切换了窗口
                    if self.current_record is None or \
                       self.current_record["app_name"] != app_name or \
                       self.current_record["window_title"] != title:

                        # 结束上一条记录
                        self._finalize_record()

                        # 开始新记录
                        self._start_new_record(app_name, title)

                        is_trading, _ = self._is_trading_hours()
                        marker = "📈" if self.current_record["is_trading_related"] else "📱"
                        trading_tag = " [交易时段]" if is_trading else ""
                        self._log(f"{marker} {app_name} - {title[:60]}{trading_tag}")

                # 定期保存（每30秒）
                save_counter += 1
                if save_counter >= 30 / config.POLL_INTERVAL:
                    self._finalize_record_snapshot()
                    self._save_records()
                    save_counter = 0

                time.sleep(config.POLL_INTERVAL)

        except Exception as e:
            self._log(f"❌ 错误: {e}")
        finally:
            # 确保最后一条记录也被保存
            self._finalize_record()
            self._save_records()
            self._remove_pid()
            self._log("\n🛑 监控已停止")

    def _finalize_record_snapshot(self):
        """快照当前记录的时长（不结束记录）"""
        if self.current_record is not None:
            now = datetime.now()
            start_time = datetime.fromisoformat(self.current_record["start_time"])
            duration = (now - start_time).total_seconds()
            self.current_record["duration_seconds"] = round(duration, 1)
            self.current_record["end_time"] = now.isoformat()

    def _log(self, message):
        """打印日志（在 pythonw 后台运行时不输出）"""
        try:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] {message}", flush=True)
        except Exception:
            pass


def main():
    monitor = AppMonitor()
    monitor.run()


if __name__ == "__main__":
    main()
