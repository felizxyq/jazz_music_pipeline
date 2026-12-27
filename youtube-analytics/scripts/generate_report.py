#!/usr/bin/env python3
"""Generate YouTube Channel Base Stats + Strategy Comparison + Insights Report (Markdown).

Usage:
    python3 scripts/generate_report.py --mode weekly
    python3 scripts/generate_report.py --mode daily
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any

import retention
import referrers
import reach

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SNAPSHOT_DIR = DATA_DIR / "snapshots"
TAGS_CSV = DATA_DIR / "video_tags.csv"
REPORTS_DIR = ROOT / "reports"

TRAFFIC_LABELS = {
    "YT_CHANNEL": "频道页",
    "SUBSCRIBER": "浏览/首页",
    "EXT_URL": "外部来源",
    "NO_LINK_OTHER": "直接/不明",
    "RELATED_VIDEO": "推荐视频",
    "YT_SEARCH": "搜索",
    "YT_OTHER_PAGE": "其他站内",
    "PLAYLIST": "播放列表",
    "NOTIFICATION": "订阅通知",
    "SHORTS": "Shorts信息流",
    "END_SCREEN": "片尾画面",
}

STRATEGY_DIMS = [
    ("series", "按系列 (Series)"),
    ("title_strategy", "按标题策略 (Title Strategy)"),
    ("thumbnail_style", "按封面风格 (Thumbnail Style)"),
    ("music_style", "按音乐风格 (Music Style)"),
]


def fmt_mmss(seconds: float | None) -> str:
    if seconds is None or pd.isna(seconds) or seconds <= 0:
        return "-"
    s = int(round(seconds))
    m, sec = divmod(s, 60)
    return f"{m}:{sec:02d}"


def fmt_num(val: float | int | None, decimals: int = 0) -> str:
    if val is None or pd.isna(val):
        return "-"
    if decimals == 0:
        return f"{int(round(val)):,}"
    return f"{val:,.{decimals}f}"


def fmt_pct(val: float | None, decimals: int = 1) -> str:
    if val is None or pd.isna(val):
        return "-"
    return f"{val:.{decimals}f}%"


def load_snapshots() -> tuple[dict[str, Any], dict[str, Any] | None]:
    files = sorted(SNAPSHOT_DIR.glob("*.json"))
    if not files:
        print(f"ERROR: No snapshots found in {SNAPSHOT_DIR}", file=sys.stderr)
        sys.exit(1)
    latest = json.loads(files[-1].read_text(encoding="utf-8"))
    latest_date = dt.date.fromisoformat(latest["snapshot_date"])

    # Find the closest prior snapshot at least 6 days earlier (for WoW comparison), else previous file
    prev = None
    if len(files) >= 2:
        target = latest_date - dt.timedelta(days=7)
        candidates = []
        for f in files[:-1]:
            try:
                d = dt.date.fromisoformat(f.stem)
                candidates.append((abs((d - target).days), f))
            except ValueError:
                continue
        if candidates:
            candidates.sort(key=lambda x: x[0])
            prev = json.loads(candidates[0][1].read_text(encoding="utf-8"))
    return latest, prev


def build_dataframe(snapshot: dict[str, Any]) -> pd.DataFrame:
    snap_date = dt.date.fromisoformat(snapshot["snapshot_date"])
    rows = []
    for v in snapshot.get("videos", []):
        life = v.get("analytics_lifetime", {}) or {}
        l7d = v.get("analytics_l7d", {}) or {}
        studio = v.get("studio_csv", {}) or {}
        traffic = v.get("traffic_sources_lifetime", {}) or {}

        pub_str = (v.get("published_at") or "")[:10]
        age_days = None
        if pub_str:
            try:
                age_days = max(0, (snap_date - dt.date.fromisoformat(pub_str)).days)
            except ValueError:
                pass

        total_t = sum(traffic.values()) if traffic else 0
        top_src = "-"
        algo_pct = None
        direct_pct = None
        if total_t > 0:
            top_code, top_cnt = max(traffic.items(), key=lambda kv: kv[1])
            top_src = f"{TRAFFIC_LABELS.get(top_code, top_code)} {top_cnt / total_t * 100:.0f}%"
            algo_views = (
                traffic.get("SUBSCRIBER", 0)
                + traffic.get("RELATED_VIDEO", 0)
                + traffic.get("YT_SEARCH", 0)
            )
            algo_pct = algo_views / total_t * 100.0
            direct_pct = traffic.get("NO_LINK_OTHER", 0) / total_t * 100.0

        views_life = int(life.get("views", v.get("public_views", 0)) or 0)
        rows.append(
            {
                "video_id": v["video_id"],
                "title": v.get("title", ""),
                "published_at": pub_str,
                "age_days": age_days,
                "duration_sec": v.get("duration_sec", 0),
                "views_life": views_life,
                "watch_hours_life": float(life.get("estimatedMinutesWatched", 0) or 0) / 60.0,
                "avd_sec": float(life.get("averageViewDuration", 0) or 0),
                "avp_pct": float(life.get("averageViewPercentage", 0) or 0),
                "subs_net_life": int(life.get("subscribersGained", 0) or 0)
                - int(life.get("subscribersLost", 0) or 0),
                "likes_life": int(v.get("public_likes", 0) or 0),
                "comments_life": int(v.get("public_comments", 0) or 0),
                "views_l7d": int(l7d.get("views", 0) or 0),
                "watch_hours_l7d": float(l7d.get("estimatedMinutesWatched", 0) or 0) / 60.0,
                "subs_net_l7d": int(l7d.get("subscribersGained", 0) or 0)
                - int(l7d.get("subscribersLost", 0) or 0),
                "impressions": studio.get("impressions"),
                "ctr_pct": studio.get("impressions_ctr_pct"),
                "unique_viewers": studio.get("unique_viewers"),
                "top_traffic": top_src,
                "algo_traffic_pct": algo_pct,
                "direct_traffic_pct": direct_pct,
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    if TAGS_CSV.exists():
        tags_df = pd.read_csv(TAGS_CSV, dtype=str).fillna("")
        keep_cols = [
            c
            for c in [
                "video_id",
                "series",
                "format",
                "title_strategy",
                "thumbnail_style",
                "music_style",
                "notes",
            ]
            if c in tags_df.columns
        ]
        df = df.merge(tags_df[keep_cols], on="video_id", how="left")
    for col in ["series", "format", "title_strategy", "thumbnail_style", "music_style", "notes"]:
        if col not in df.columns:
            df[col] = ""
        df[col] = df[col].fillna("").astype(str).str.strip()

    return df


def render_strategy_table(df: pd.DataFrame, col: str) -> str | None:
    tagged = df[df[col] != ""].copy()
    if tagged.empty:
        return None
    has_ctr = tagged["ctr_pct"].notna().any()
    grouped = (
        tagged.groupby(col, as_index=False)
        .agg(
            videos=("video_id", "count"),
            med_views=("views_life", "median"),
            avg_views=("views_life", "mean"),
            med_avd=("avd_sec", "median"),
            avg_avp=("avp_pct", "mean"),
            watch_hrs=("watch_hours_life", "sum"),
            med_ctr=("ctr_pct", "median"),
        )
        .sort_values("med_views", ascending=False)
    )

    lines = []
    if has_ctr:
        lines.append(
            f"| {col} | 视频数 | 观看中位数 | 观看均值 | 平均观看时长(中位) | 平均完播率 | 累计观看(h) | CTR 中位数 |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    else:
        lines.append(
            f"| {col} | 视频数 | 观看中位数 | 观看均值 | 平均观看时长(中位) | 平均完播率 | 累计观看(h) |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|")

    for _, r in grouped.iterrows():
        base = (
            f"| {r[col]} | {int(r['videos'])} | {fmt_num(r['med_views'])} | "
            f"{fmt_num(r['avg_views'])} | {fmt_mmss(r['med_avd'])} | "
            f"{fmt_pct(r['avg_avp'])} | {fmt_num(r['watch_hrs'], 1)} |"
        )
        if has_ctr:
            base += f" {fmt_pct(r['med_ctr'])} |"
        lines.append(base)
    return "\n".join(lines)


def build_insights(df: pd.DataFrame) -> list[str]:
    insights: list[str] = []
    if df.empty:
        return ["- 暂无视频数据。"]

    # 1. Packaging x Retention 2x2 Diagnosis
    ctr_df = df[df["ctr_pct"].notna() & (df["views_life"] > 0)].copy()
    if len(ctr_df) >= 2:
        med_ctr = float(ctr_df["ctr_pct"].median())
        med_avd = float(ctr_df["avd_sec"].median())
        insights.append(
            f"### 包装力 (CTR) × 留存力 (AVD) 四象限诊断（基准线：CTR {med_ctr:.1f}% / AVD {fmt_mmss(med_avd)}）"
        )
        q_star, q_clickbait, q_gem, q_fix = [], [], [], []
        for _, r in ctr_df.iterrows():
            hi_ctr = r["ctr_pct"] >= med_ctr
            hi_avd = r["avd_sec"] >= med_avd
            label = f"`{r['title'][:32]}` (CTR {r['ctr_pct']:.1f}%, AVD {fmt_mmss(r['avd_sec'])})"
            if hi_ctr and hi_avd:
                q_star.append(label)
            elif hi_ctr and not hi_avd:
                q_clickbait.append(label)
            elif not hi_ctr and hi_avd:
                q_gem.append(label)
            else:
                q_fix.append(label)

        if q_star:
            insights.append(f"- **🏆 爆款模板（高 CTR + 高留存）**：{'; '.join(q_star[:5])}")
        if q_gem:
            insights.append(
                f"- **🎵 音乐强、包装弱（低 CTR + 高留存 — 优先换封面/标题测试）**：{'; '.join(q_gem[:5])}"
            )
        if q_clickbait:
            insights.append(
                f"- **🎨 封面强、留存弱（高 CTR + 低留存 — 检查前30秒与曲风预期匹配度）**：{'; '.join(q_clickbait[:5])}"
            )
        if q_fix:
            insights.append(f"- **🔧 待整体优化（低 CTR + 低留存）**：{'; '.join(q_fix[:5])}")
    else:
        insights.append("### 包装力 × 留存力诊断（累计 CTR 样本不足，暂用「推荐流量占比 × AVD」替代）")
        insights.append(
            "- 近 28 天曝光和 CTR 见自动报表，未与累计观看混算。"
        )
        valid = df[df["views_life"] > 0].copy()
        if not valid.empty:
            med_avd = float(valid["avd_sec"].median())
            high_ret = valid[valid["avd_sec"] >= med_avd].sort_values("avd_sec", ascending=False)
            top_names = [
                f"`{r['title'][:32]}` (AVD {fmt_mmss(r['avd_sec'])}, 完播 {fmt_pct(r['avp_pct'])})"
                for _, r in high_ret.head(3).iterrows()
            ]
            insights.append(f"- **留存表现最佳（高 AVD）**：{'; '.join(top_names)}")

    # 2. Traffic Source Signals
    t_df = df[df["direct_traffic_pct"].notna() & (df["views_life"] >= 10)]
    if not t_df.empty:
        high_direct = t_df[t_df["direct_traffic_pct"] >= 45]
        high_algo = t_df[t_df["algo_traffic_pct"] >= 45]
        insights.append("\n### 流量结构信号")
        if not high_algo.empty:
            items = [
                f"`{r['title'][:28]}` (推荐/首页/搜索占比 {r['algo_traffic_pct']:.0f}%)"
                for _, r in high_algo.sort_values("algo_traffic_pct", ascending=False).head(3).iterrows()
            ]
            insights.append(f"- **已触发自然推荐流量的视频**：{'; '.join(items)}")
        if not high_direct.empty:
            items = [
                f"`{r['title'][:28]}` (直接/不明占比 {r['direct_traffic_pct']:.0f}%)"
                for _, r in high_direct.sort_values("direct_traffic_pct", ascending=False).head(3).iterrows()
            ]
            insights.append(
                f"- **冷启动阶段/偏直接流量**（样本尚小或偏外链/自访，尚未进入首页推荐池）：{'; '.join(items)}"
            )

    # 3. Strategy Winners & Action Items
    insights.append("\n### 策略对比结论与下一步建议")
    any_winner = False
    for col, title in STRATEGY_DIMS:
        tagged = df[df[col] != ""]
        if tagged[col].nunique() >= 2:
            any_winner = True
            agg = tagged.groupby(col).agg(
                med_views=("views_life", "median"),
                med_avd=("avd_sec", "median"),
                cnt=("video_id", "count"),
            )
            best_v = agg["med_views"].idxmax()
            best_avd = agg["med_avd"].idxmax()
            insights.append(
                f"- **{title}**：流量最高是 `{best_v}`（中位 {fmt_num(agg.loc[best_v, 'med_views'])} views, n={int(agg.loc[best_v, 'cnt'])}）；"
                f"留存最好是 `{best_avd}`（中位 AVD {fmt_mmss(agg.loc[best_avd, 'med_avd'])}）。"
            )
    if not any_winner:
        untagged_cnt = int((df["series"] == "").sum())
        insights.append(
            f"- 当前有 **{untagged_cnt}** 个视频尚未填写策略标签。请在 `data/video_tags.csv` 中补齐 `series`、`title_strategy`、`thumbnail_style`、`music_style` 后，下次报告将自动输出各维度赢家对比。"
        )

    return insights


def load_dotenv() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def send_webhook_if_configured(title: str, summary_text: str) -> None:
    load_dotenv()
    url = os.environ.get("NOTIFY_WEBHOOK_URL", "").strip()
    if not url:
        return
    # Compatible with Feishu / Lark custom bot webhook
    payload = {
        "msg_type": "text",
        "content": {"text": f"{title}\n\n{summary_text[:3500]}"},
    }
    try:
        resp = requests.post(url, json=payload, timeout=15)
        print(f"Webhook notified: HTTP {resp.status_code}")
    except Exception as exc:
        print(f"WARN: Webhook failed: {exc}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate YouTube analytics & insights report.")
    parser.add_argument("--mode", choices=["daily", "weekly"], default="weekly")
    args = parser.parse_args()

    latest, prev = load_snapshots()
    snap_date = latest["snapshot_date"]
    ch = latest["channel"]
    df = build_dataframe(latest)

    l7d_views = int(df["views_l7d"].sum()) if not df.empty else 0
    l7d_hours = float(df["watch_hours_l7d"].sum()) if not df.empty else 0.0
    l7d_subs = int(df["subs_net_l7d"].sum()) if not df.empty else 0
    avg_avd = float(df[df["views_life"] > 0]["avd_sec"].mean()) if not df.empty else 0.0
    avg_avp = float(df[df["views_life"] > 0]["avp_pct"].mean()) if not df.empty else 0.0

    prev_note = ""
    if prev:
        prev_ch = prev.get("channel", {})
        d_subs = ch.get("subscriber_count", 0) - prev_ch.get("subscriber_count", 0)
        d_views = ch.get("view_count", 0) - prev_ch.get("view_count", 0)
        prev_note = f"（对比 {prev['snapshot_date']}：订阅 {d_subs:+d}，总观看 {d_views:+d}）"

    title = f"# YouTube 频道{'周报' if args.mode == 'weekly' else '日报'} — {ch['title']} ({snap_date})"
    lines: list[str] = [title, ""]

    # Part 1: Base Metrics
    lines.append("## 1. 基础数据统计")
    lines.append("")
    lines.append(f"### 1.1 频道大盘 {prev_note}")
    lines.append("")
    lines.append("| 总订阅 | 总视频数 | 累计观看 | 近7天观看 | 近7天观看时长(h) | 近7天净增订阅 | 单视频平均观看时长 | 平均完播率 |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
    lines.append(
        f"| {fmt_num(ch.get('subscriber_count'))} | {fmt_num(ch.get('video_count'))} | "
        f"{fmt_num(ch.get('view_count'))} | {fmt_num(l7d_views)} | "
        f"{fmt_num(l7d_hours, 1)} | {l7d_subs:+d} | {fmt_mmss(avg_avd)} | {fmt_pct(avg_avp)} |"
    )
    lines.append("")

    # Per-video table
    lines.append("### 1.2 单视频表现明细（按发布时间倒序）")
    lines.append("")
    lines.append("| 发布日期 | 天数 | 系列 | 标题 | 累计观看 | 近7天 | 观看时长(h) | AVD | 完播率 | 展示次数 | CTR | 主流量来源 |")
    lines.append("|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for _, r in df.sort_values("published_at", ascending=False).iterrows():
        short_title = r["title"][:34] + ("…" if len(r["title"]) > 34 else "")
        series = r["series"] or "-"
        lines.append(
            f"| {r['published_at']} | {fmt_num(r['age_days'])} | {series} | {short_title.replace(chr(124), chr(65372))} | "
            f"{fmt_num(r['views_life'])} | {fmt_num(r['views_l7d'])} | "
            f"{fmt_num(r['watch_hours_life'], 1)} | {fmt_mmss(r['avd_sec'])} | "
            f"{fmt_pct(r['avp_pct'])} | {fmt_num(r['impressions'])} | "
            f"{fmt_pct(r['ctr_pct'])} | {r['top_traffic']} |"
        )
    lines.append("")

    lines.extend(reach.render(latest))
    # Strategy dimension tables
    lines.append("### 1.3 策略维度对比")
    lines.append("")
    rendered_any = False
    for col, heading in STRATEGY_DIMS:
        tbl = render_strategy_table(df, col)
        if tbl:
            rendered_any = True
            lines.append(f"#### {heading}")
            lines.append("")
            lines.append(tbl)
            lines.append("")
    if not rendered_any:
        lines.append("> 尚未在 `data/video_tags.csv` 填写策略标签，补齐后此处会自动生成各维度对比表。")
        lines.append("")

    lines.extend(retention.report(latest["videos"]))
    lines.extend(referrers.report(latest, DATA_DIR / "source_styles.csv"))

    # Part 2: Analysis & Insights
    lines.append("## 2. 分析与 Insights")
    lines.append("")
    lines.extend(build_insights(df))
    lines.append("")

    report_md = "\n".join(lines)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORTS_DIR / f"{args.mode}_{snap_date}.md"
    out_path.write_text(report_md, encoding="utf-8")
    print(f"Generated report: {out_path}")

    send_webhook_if_configured(title, report_md)


if __name__ == "__main__":
    main()
