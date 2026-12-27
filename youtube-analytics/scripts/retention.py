"""Lifetime audience retention. Ratios are fractions and can exceed 1 on replay."""
import math
import re
from bisect import bisect_left

SECONDS = (30, 60, 180, 300, 600, 1200)


def chapters(description, duration):
    """Keep only timestamps, not the description. Require a timeline from zero."""
    starts = []
    for line in description.splitlines():
        match = re.match(r"^\s*(?:[-*•]\s*)?\[?(?:(\d+):)?(\d{1,2}):([0-5]\d)(?![\d:])", line)
        if not match:
            continue
        h, m, s = map(int, match.groups(default="0"))
        t = h * 3600 + m * 60 + s
        if (h and m >= 60) or t >= duration or (starts and t <= starts[-1]):
            return []
        starts.append(t)
    return starts if len(starts) >= 2 and starts[0] == 0 else []


def sample(curve, ratio):
    """Interpolate only within adjacent API buckets, never extrapolate."""
    xs = [row["elapsedVideoTimeRatio"] for row in curve]
    i = bisect_left(xs, ratio)
    if i < len(xs) and math.isclose(xs[i], ratio):
        return {"value": curve[i]["audienceWatchRatio"], "estimated": False}
    if not i or i == len(xs) or xs[i] - xs[i-1] > 0.010001:
        return None
    a, b = (row["audienceWatchRatio"] for row in curve[i-1:i+1])
    weight = (ratio - xs[i-1]) / (xs[i] - xs[i-1])
    return {"value": round(a + weight * (b - a), 6), "estimated": True}


def collect(api, video, start, end):
    vid, duration = video["video_id"], video["duration_sec"]
    if not duration:
        return {"status": "unknown_duration"}
    try:
        response = api.reports().query(
            ids="channel==MINE", startDate=start, endDate=end,
            dimensions="elapsedVideoTimeRatio", filters=f"video=={vid}",
            metrics="audienceWatchRatio,relativeRetentionPerformance",
        ).execute(num_retries=2)
        names = [h["name"] for h in response.get("columnHeaders", [])]
        rows = [dict(zip(names, row)) for row in response.get("rows") or []]
        curve = sorted((r for r in rows if r.get("audienceWatchRatio") is not None),
                       key=lambda r: r["elapsedVideoTimeRatio"])
        if not curve:
            return {"status": "no_data"}
        points = {str(t): sample(curve, t / duration) for t in SECONDS if t <= duration}
        # Compare one bucket either side of the transition. Never invent a 0s baseline.
        transitions = []
        for index, t in enumerate(video.get("chapter_starts_sec", [])[1:], 2):
            transitions.append({"chapter": index, "at_sec": t,
                                "before": sample(curve, t / duration - .01),
                                "after": sample(curve, t / duration + .01)})
        return {"status": "ok", "start": start, "end": end, "curve": curve,
                "checkpoints_sec": points, "transitions": transitions}
    except Exception as exc:
        # An optional report must not block the channel snapshot or log auth details.
        print(f"Retention unavailable for {vid}: {type(exc).__name__} "
              f"{getattr(getattr(exc, 'resp', None), 'status', '')}")
        return {"status": "error"}


def pct(point):
    if not point:
        return "—"
    return ("≈" if point["estimated"] else "") + f"{point['value']:.1%}"


def report(videos):
    if not any("retention_lifetime" in v for v in videos):
        return []
    lines = ["### 1.4 累计观众留存", "",
             "≈ 为相邻采样点插值，— 为无可用数据。重复播放可能使比例超过 100%。", "",
             "| 视频 | 30秒 | 1分 | 3分 | 5分 | 10分 | 20分 | 状态 |",
             "|---|---:|---:|---:|---:|---:|---:|---|"]
    changes = []
    for v in videos:
        data = v.get("retention_lifetime")
        if not data:
            continue
        title = v["title"][:36].replace("|", "｜")
        link = f"[{title}](https://youtu.be/{v['video_id']})"
        cells = [pct(data.get("checkpoints_sec", {}).get(str(t))) for t in SECONDS]
        lines.append("| " + " | ".join([link, *cells, data["status"]]) + " |")
        for change in data.get("transitions", [])[:3]:
            m, s = divmod(change["at_sec"], 60)
            changes.append(f"| {link} | {change['chapter']} | {m}:{s:02} | "
                           f"{pct(change['before'])} | {pct(change['after'])} |")
    if changes:
        lines.extend(["", "#### 前三次章节切换", "",
                      "按简介时间轴，取切换前后各视频全长的 1%。章节未必对应歌曲，变化不能直接归因于换曲。", "",
                      "| 视频 | 进入章节 | 时间 | 切换前 | 切换后 |", "|---|---:|---:|---:|---:|", *changes])
    return lines + [""]
