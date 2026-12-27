"""Suggested-video sources. Use YouTube reporting dates, not UTC publication dates."""
import csv
import datetime as dt
import re
from collections import defaultdict
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Los_Angeles")
STYLES = {"photo": "摄影", "anime": "动漫", "watercolor": "水彩", "other": "其他"}


def query(api, vid, start, end, detail):
    args = dict(ids="channel==MINE", startDate=start, endDate=end,
                metrics="views,estimatedMinutesWatched", sort="-views",
                dimensions="insightTrafficSourceType", filters=f"video=={vid}")
    if detail:
        args.update(dimensions="insightTrafficSourceDetail", maxResults=50)
        args["filters"] += ";insightTrafficSourceType==RELATED_VIDEO"
    return api.reports().query(**args).execute(num_retries=2).get("rows") or []


def collect(api, video, now):
    """First 7 reporting dates including publication. Exclude today in Pacific time."""
    result = {"status": "pending", "sources": []}
    try:
        start = dt.datetime.fromisoformat(video["published_at"].replace("Z", "+00:00")).astimezone(PACIFIC).date()
        today = now.astimezone(PACIFIC).date()
        end = min(start + dt.timedelta(days=6), today - dt.timedelta(days=1))
        if end < start:
            return result
        result.update(start=str(start), end=str(end), days=(end-start).days+1,
                      mature=today >= start + dt.timedelta(days=9))
        vid = video["video_id"]
        rows = query(api, vid, str(start), str(end), False)
        totals = next((r for r in rows if r[0] == "RELATED_VIDEO"), None)
        if not totals:
            return dict(result, status="no_data")
        result.update(views=int(totals[1]), minutes=float(totals[2]))
        rows = query(api, vid, str(start), str(end), True)
        result["sources"] = [
            dict(video_id=key, views=int(views), minutes=float(minutes))
            for key, views, minutes in rows if re.fullmatch(r"[A-Za-z0-9_-]{11}", str(key))
        ]
        result["status"] = "ok" if result["sources"] else "no_detail"
    except Exception as exc:
        result["status"] = "error"
        print("Suggested traffic:", video["video_id"], type(exc).__name__,
              getattr(getattr(exc, "resp", None), "status", ""))
    return result


def metadata(api, ids):
    out = {}
    keys = sorted(set(ids))
    for i in range(0, len(keys), 50):
        try:
            items = api.videos().list(part="snippet,statistics,status",
                                      id=",".join(keys[i:i+50])).execute(num_retries=2)
            for item in items.get("items", []):
                if item.get("status", {}).get("privacyStatus") != "public":
                    continue
                sn = item["snippet"]
                images = sn.get("thumbnails", {})
                url = next((images[k]["url"] for k in ("high", "medium", "default") if k in images), "")
                out[item["id"]] = dict(title=sn["title"], channel=sn["channelTitle"],
                                       channel_id=sn["channelId"], thumbnail=url,
                                       public_views=item.get("statistics", {}).get("viewCount"))
        except Exception as exc:
            print("Suggested metadata unavailable:", type(exc).__name__)
    return out


def attach(analytics, data, videos, now):
    targets = [v for v in videos if v.get("privacy_status") == "public"][:60]
    for v in targets:
        v["suggested_first_week"] = collect(analytics, v, now)
    sources = [s for v in targets for s in v["suggested_first_week"]["sources"]]
    catalog = metadata(data, [s["video_id"] for s in sources])
    # The repository is public. Do not publish IDs for inaccessible/private sources.
    for s in sources:
        if s["video_id"] not in catalog:
            s["video_id"] = None
    return catalog


def label(text):
    return " ".join(text.split())[:46].translate(str.maketrans("|[]<>", "｜［］＜＞"))


def report(snapshot, tags_path):
    videos = [v for v in snapshot["videos"] if "suggested_first_week" in v]
    if not videos:
        return []
    catalog = snapshot.get("suggested_catalog", {})
    tags = {}
    if tags_path.exists():
        with tags_path.open(encoding="utf-8-sig") as f:
            tags = {r.get("video_id"): r.get("style") for r in csv.DictReader(f)}
    lines = ["### 1.5 哪些视频带来了推荐观看？", "",
             "发布日算第 1 天，按美国太平洋时间统计至第 7 天。满 7 天再留 2 天等回填，仍可能修订。"
             "推荐含主动点击，无法识别自动连播。— 代表未取得数据。", "",
             "| 作品 | 窗口 | 推荐播放 | 推荐分钟 | 分钟/次 | 可识别播放 | 状态 |",
             "|---|---|---:|---:|---:|---:|---|"]
    pairs = []
    channels = defaultdict(set)
    anime = defaultdict(set)
    watch = defaultdict(float)
    counts = defaultdict(int)
    for v in videos:
        r = v["suggested_first_week"]
        name = label(v["title"])
        views = r.get("views")
        known = sum(s["views"] for s in r["sources"] if s["video_id"] in catalog)
        window = "首周" if r.get("mature") else f"暂计{r.get('days', 0)}天"
        mean = f"{r['minutes']/views:.2f}" if views else "—"
        coverage = f"{known}/{views}" if views and r["status"] == "ok" else "—"
        lines.append(f"| {name} | {window} | {r.get('views','—')} | {r.get('minutes','—')} | "
                     f"{mean} | {coverage} | {r['status']} |")
        if not r.get("mature"):
            continue
        for s in r["sources"]:
            key = s["video_id"]
            if key not in catalog or not s["views"]:
                continue
            info = catalog[key]
            style = tags.get(key)
            channel = info["channel_id"]
            channels[channel].add(v["video_id"])
            if style == "anime" and channel != snapshot["channel"]["channel_id"]:
                anime[channel].add(v["video_id"])
            group = STYLES.get(style, "待标注")
            counts[group] += s["views"]
            watch[group] += s["minutes"]
            pairs.append((s["minutes"], key, name, s["views"], group))
    lines.extend(["", "#### 假设：同一外部频道的动漫封面视频能为至少两条 JFR 作品带来推荐播放", "",
                  "仅看首周窗口成熟的作品，每条取播放量前 50 个来源。风格按来源视频逐条标注，"
                  "不由标题猜测。下表仅反映已识别来源，不能证明封面导致推荐。", ""])
    hits = [c for c in anime if len(anime[c]) >= 2]
    lines.append("观察到重复来源频道数：" + str(len(hits)) if hits else
                 "证据不足，尚未观察到已标注的重复动漫来源。")
    if pairs:
        lines.extend(["", "| 来源封面 | 推荐播放 | 推荐分钟 | 分钟/次 |",
                      "|---|---:|---:|---:|"])
        for group, n in counts.items():
            lines.append(f"| {group} | {n} | {watch[group]:.1f} | {watch[group]/n:.2f} |")
        lines.extend(["", "| 上游视频 | 频道 | 该频道带到几条作品 | 封面 | JFR 作品 | 播放 | 分钟 |",
                      "|---|---|---:|---|---|---:|---:|"])
        for minutes, key, name, n, group in sorted(pairs, reverse=True)[:20]:
            info = catalog[key]
            thumb = info["thumbnail"]
            image = f"[{group}]({thumb})" if thumb else group
            lines.append(f"| [{label(info['title'])}](https://youtu.be/{key}) | "
                         f"{label(info['channel'])} | {len(channels[info['channel_id']])} | "
                         f"{image} | {name} | {n} | {minutes:.1f} |")
    return lines + [""]
