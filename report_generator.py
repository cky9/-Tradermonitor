# -*- coding: utf-8 -*-
"""
交易分心源监控工具 - 数据分析与报告生成

功能：
- 读取指定日期的 JSON 日志
- 统计各应用使用时长和切换频率
- 识别交易时段的分心源
- 输出 Markdown 格式报告

使用方式：
  python report_generator.py              # 生成今日报告
  python report_generator.py 2026-03-12   # 生成指定日期报告
"""

import json
import os
import sys
from collections import defaultdict
from datetime import datetime, date, timedelta

import config


class ReportGenerator:
    """日志分析与报告生成器"""

    def __init__(self, target_date=None):
        if target_date is None:
            self.target_date = date.today().isoformat()
        else:
            self.target_date = target_date

        self.log_file = os.path.join(config.LOG_DIR, f"{self.target_date}.json")
        self.records = []

    def load_data(self):
        """加载日志数据"""
        if not os.path.exists(self.log_file):
            print(f"❌ 未找到 {self.target_date} 的日志文件: {self.log_file}")
            return False

        with open(self.log_file, "r", encoding="utf-8") as f:
            self.records = json.load(f)

        if not self.records:
            print(f"⚠️ {self.target_date} 的日志为空")
            return False

        print(f"✅ 已加载 {len(self.records)} 条记录")
        return True

    def _aggregate_by_app(self, records=None):
        """按应用汇总使用时长和切换次数"""
        if records is None:
            records = self.records

        app_stats = defaultdict(lambda: {
            "total_seconds": 0,
            "switch_count": 0,
            "titles": defaultdict(float),
            "is_trading_related": False,
        })

        for r in records:
            app = r["app_name"]
            duration = r.get("duration_seconds", 0)
            title = r.get("window_title", "")

            app_stats[app]["total_seconds"] += duration
            app_stats[app]["switch_count"] += 1
            app_stats[app]["titles"][title] += duration
            if r.get("is_trading_related"):
                app_stats[app]["is_trading_related"] = True

        return dict(app_stats)

    def _get_trading_session_records(self):
        """获取交易时段内的记录"""
        return [r for r in self.records if r.get("is_trading_hours")]

    def _get_distractions(self, trading_records):
        """获取交易时段内的分心记录"""
        return [
            r for r in trading_records
            if not r.get("is_trading_related")
            and r.get("duration_seconds", 0) >= config.DISTRACTION_THRESHOLD_SECONDS
        ]

    def _format_duration(self, seconds):
        """格式化时长"""
        if seconds < 60:
            return f"{seconds:.0f}秒"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}分钟"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}小时"

    def _build_time_buckets(self, records):
        """按时间段分桶统计"""
        bucket_size = config.REPORT_TIME_BUCKET_MINUTES
        buckets = defaultdict(lambda: {"trading": 0, "distraction": 0, "count": 0})

        for r in records:
            try:
                start = datetime.fromisoformat(r["start_time"])
                # 计算所属时间桶
                bucket_key = f"{start.hour:02d}:{(start.minute // bucket_size) * bucket_size:02d}"
                duration = r.get("duration_seconds", 0)

                if r.get("is_trading_related"):
                    buckets[bucket_key]["trading"] += duration
                else:
                    if duration >= config.DISTRACTION_THRESHOLD_SECONDS:
                        buckets[bucket_key]["distraction"] += duration
                        buckets[bucket_key]["count"] += 1
            except (ValueError, KeyError):
                continue

        return dict(buckets)

    def generate(self):
        """生成完整报告"""
        os.makedirs(config.REPORT_DIR, exist_ok=True)

        # 全天数据
        all_stats = self._aggregate_by_app()
        total_tracked = sum(s["total_seconds"] for s in all_stats.values())

        # 交易时段数据
        trading_records = self._get_trading_session_records()
        trading_stats = self._aggregate_by_app(trading_records)
        total_trading = sum(s["total_seconds"] for s in trading_stats.values())

        # 分心数据
        distractions = self._get_distractions(trading_records)
        distraction_stats = self._aggregate_by_app(distractions)
        total_distraction = sum(s["total_seconds"] for s in distraction_stats.values())

        # 时间桶
        trading_buckets = self._build_time_buckets(trading_records)

        # 构建报告
        lines = []
        lines.append(f"# 📊 应用使用监控报告 — {self.target_date}\n")
        lines.append(f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
        lines.append(f"> 总记录数: {len(self.records)} 条 | 总监控时长: {self._format_duration(total_tracked)}\n")

        # ---- 全天概览 ----
        lines.append("\n---\n")
        lines.append("## 📱 全天应用使用概览\n")
        sorted_apps = sorted(all_stats.items(), key=lambda x: x[1]["total_seconds"], reverse=True)

        lines.append("| 排名 | 应用 | 类型 | 使用时长 | 占比 | 切换次数 |")
        lines.append("|---:|:---|:---:|:---|:---:|---:|")

        for i, (app, stats) in enumerate(sorted_apps[:20], 1):
            pct = (stats["total_seconds"] / total_tracked * 100) if total_tracked > 0 else 0
            app_type = "📈 交易" if stats["is_trading_related"] else "📱 其他"
            lines.append(
                f"| {i} | {app} | {app_type} | "
                f"{self._format_duration(stats['total_seconds'])} | "
                f"{pct:.1f}% | {stats['switch_count']} |"
            )

        # ---- 交易时段分析 ----
        lines.append("\n---\n")
        lines.append("## ⏰ 交易时段分析\n")

        if not trading_records:
            lines.append("> 今日无交易时段记录\n")
        else:
            trading_focus = total_trading - total_distraction
            focus_pct = (trading_focus / total_trading * 100) if total_trading > 0 else 0
            distraction_pct = (total_distraction / total_trading * 100) if total_trading > 0 else 0

            lines.append(f"| 指标 | 数值 |")
            lines.append(f"|:---|:---|")
            lines.append(f"| 交易时段总时长 | {self._format_duration(total_trading)} |")
            lines.append(f"| 交易相关用时 | {self._format_duration(trading_focus)} ({focus_pct:.1f}%) |")
            lines.append(f"| **分心总时长** | **{self._format_duration(total_distraction)} ({distraction_pct:.1f}%)** |")
            lines.append(f"| 分心次数 | {len(distractions)} 次 |")

            if distractions:
                avg_distraction = total_distraction / len(distractions)
                max_distraction = max(d.get("duration_seconds", 0) for d in distractions)
                lines.append(f"| 平均每次分心时长 | {self._format_duration(avg_distraction)} |")
                lines.append(f"| 最长单次分心 | {self._format_duration(max_distraction)} |")

        # ---- 分心源排名 ----
        lines.append("\n---\n")
        lines.append("## 🎯 交易时段分心源排名\n")

        if not distraction_stats:
            lines.append("> 太棒了！今日交易时段无显著分心 🎉\n")
        else:
            sorted_distractions = sorted(
                distraction_stats.items(),
                key=lambda x: x[1]["total_seconds"],
                reverse=True
            )

            lines.append("| 排名 | 分心应用 | 分心时长 | 占分心总时长 | 切换次数 |")
            lines.append("|---:|:---|:---|:---:|---:|")

            for i, (app, stats) in enumerate(sorted_distractions[:15], 1):
                pct = (stats["total_seconds"] / total_distraction * 100) if total_distraction > 0 else 0
                lines.append(
                    f"| {i} | {app} | "
                    f"{self._format_duration(stats['total_seconds'])} | "
                    f"{pct:.1f}% | {stats['switch_count']} |"
                )

            # 显示每个分心应用的具体窗口标题
            lines.append("\n### 📝 分心详情（按应用展开）\n")
            for app, stats in sorted_distractions[:10]:
                lines.append(f"\n**{app}** — 共 {self._format_duration(stats['total_seconds'])}\n")
                sorted_titles = sorted(stats["titles"].items(), key=lambda x: x[1], reverse=True)
                for title, dur in sorted_titles[:5]:
                    display_title = title[:80] if title else "(无标题)"
                    lines.append(f"- `{display_title}` — {self._format_duration(dur)}")
                lines.append("")

        # ---- 分心时间线 ----
        lines.append("\n---\n")
        lines.append("## 📈 分心频率时间线\n")

        if trading_buckets:
            lines.append("| 时间段 | 交易用时 | 分心用时 | 分心次数 | 分心占比 |")
            lines.append("|:---|:---|:---|---:|:---:|")

            for bucket_key in sorted(trading_buckets.keys()):
                b = trading_buckets[bucket_key]
                bucket_total = b["trading"] + b["distraction"]
                dist_pct = (b["distraction"] / bucket_total * 100) if bucket_total > 0 else 0

                # 可视化指标
                bar_len = min(int(dist_pct / 5), 20)
                bar = "🟥" * bar_len + "🟩" * (20 - bar_len) if bucket_total > 0 else ""

                lines.append(
                    f"| {bucket_key} | {self._format_duration(b['trading'])} | "
                    f"{self._format_duration(b['distraction'])} | "
                    f"{b['count']} | {dist_pct:.0f}% {bar} |"
                )
        else:
            lines.append("> 无交易时段数据\n")

        # ---- 建议 ----
        lines.append("\n---\n")
        lines.append("## 💡 改善建议\n")

        suggestions = self._generate_suggestions(
            distraction_stats, distractions, trading_buckets, total_distraction, total_trading
        )
        for s in suggestions:
            lines.append(f"- {s}")

        # 写入报告文件
        report_content = "\n".join(lines)
        report_file = os.path.join(config.REPORT_DIR, f"{self.target_date}.md")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(report_content)

        print(f"\n📄 报告已生成: {report_file}")
        return report_file

    def _generate_suggestions(self, distraction_stats, distractions, buckets, total_distraction, total_trading):
        """基于分心模式生成改善建议"""
        suggestions = []

        if not distraction_stats:
            suggestions.append("✅ 今日专注度很好，继续保持！")
            return suggestions

        # 找出最大分心源
        top_distraction = max(distraction_stats.items(), key=lambda x: x[1]["total_seconds"])
        suggestions.append(
            f"🔴 **最大分心源是 `{top_distraction[0]}`**，"
            f"占分心时间的 {top_distraction[1]['total_seconds'] / total_distraction * 100:.0f}%。"
            f"考虑在交易时段关闭或最小化该应用。"
        )

        # 分心占比过高
        if total_trading > 0:
            distraction_pct = total_distraction / total_trading * 100
            if distraction_pct > 30:
                suggestions.append(
                    f"⚠️ 交易时段分心占比达到 **{distraction_pct:.0f}%**，严重影响交易专注力。"
                    f"建议设置「专注模式」，仅保留交易软件和必要工具。"
                )
            elif distraction_pct > 15:
                suggestions.append(
                    f"🔶 交易时段分心占比 **{distraction_pct:.0f}%**，有一定改善空间。"
                )

        # 频繁切换
        total_switches = sum(s["switch_count"] for s in distraction_stats.values())
        if total_switches > 20:
            suggestions.append(
                f"🔄 交易时段共切换到非交易应用 **{total_switches} 次**，"
                f"频繁切换会打断交易思路。建议集中处理非交易事务。"
            )

        # 找出分心高峰时段
        if buckets:
            peak_bucket = max(buckets.items(), key=lambda x: x[1]["distraction"])
            if peak_bucket[1]["distraction"] > 0:
                suggestions.append(
                    f"⏰ 分心高峰时段在 **{peak_bucket[0]}**，"
                    f"该时段分心了 {self._format_duration(peak_bucket[1]['distraction'])}。"
                    f"留意该时段的交易纪律。"
                )

        # 检测常见分心类型
        common_distractions = {
            "微信": "社交软件",
            "wechat": "社交软件",
            "qq": "社交软件",
            "telegram": "社交软件",
            "chrome": "浏览器",
            "firefox": "浏览器",
            "edge": "浏览器",
            "msedge": "浏览器",
            "bilibili": "视频娱乐",
            "youtube": "视频娱乐",
            "douyin": "短视频",
            "weibo": "社交媒体",
        }

        for app, stats in distraction_stats.items():
            app_lower = app.lower()
            for keyword, category in common_distractions.items():
                if keyword in app_lower:
                    suggestions.append(
                        f"📵 检测到 **{category}** 类应用 (`{app}`) 在交易时段使用了 "
                        f"{self._format_duration(stats['total_seconds'])}，"
                        f"建议交易时段屏蔽通知或关闭。"
                    )
                    break

        return suggestions


def main():
    target_date = None
    if len(sys.argv) > 1:
        target_date = sys.argv[1]

    generator = ReportGenerator(target_date)

    if generator.load_data():
        report_path = generator.generate()
        print(f"\n✨ 完成！请查看报告: {report_path}")
    else:
        print("\n💡 提示: 请先运行 app_monitor.py 收集数据")


if __name__ == "__main__":
    main()
