"""Daily YouTube Reporting API reach. Cache only aggregates, never URLs or queries."""
import csv
import datetime as dt
import gzip
import io
import json
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

BASE = "https://youtubereporting.googleapis.com/v1/"
PT = ZoneInfo("America/Los_Angeles")
TYPES = ("channel_reach_basic_a1", "channel_reach_combined_a1")


def pages(session, path, key):
    params = {}
    while True:
        r = session.get(BASE + path, params=params, timeout=30)
        r.raise_for_status()
        obj = r.json()
        yield from obj.get(key, [])
        if not obj.get("nextPageToken"):
            return
        params = {"pageToken": obj["nextPageToken"]}


def job(session, kind):
    for j in pages(session, "jobs", "jobs"):
        if j["reportTypeId"] == kind and not j.get("expireTime"):
            return j["id"]
    r = session.post(BASE + "jobs", json={"reportTypeId": kind, "name": "JFR " + kind}, timeout=30)
    r.raise_for_status()
    return r.json()["id"]


def parse(data, channel, day, combined):
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    required = {"channel_id", "date", "video_id", "video_thumbnail_impressions",
                "video_thumbnail_impressions_ctr"}
    if combined:
        required.add("traffic_source_type")
    if not required.issubset(rows.fieldnames or []):
        raise ValueError("columns")
    result = {}
    for r in rows:
        vid = r["video_id"]
        if not vid or r["channel_id"] != channel:
            continue
        if r["date"].replace("-", "") != day.replace("-", ""):
            raise ValueError("date")
        n = int(r["video_thumbnail_impressions"])
        if n <= 0:
            continue
        raw = r["video_thumbnail_impressions_ctr"]
        rate = float(raw) if raw else None
        if rate is not None and not 0 <= rate <= 100:
            raise ValueError("rate")
        source = r["traffic_source_type"] if combined else "all"
        keys = [source]
        detail = r.get("traffic_source_detail") or ""
        if source == "7" and re.fullmatch(r"[\w-]{11}", detail, re.ASCII):
            keys.append("video:" + detail)
        for key in keys:
            pair = result.setdefault(vid, {}).setdefault(key, [0, 0.0])
            pair[0] += n
            pair[1] = None if rate is None or pair[1] is None else pair[1] + n * rate
    return result


def sync(session, kind, folder, channel):
    jid = job(session, kind)
    newest = {}
    for r in pages(session, "jobs/" + jid + "/reports", "reports"):
        day = dt.datetime.fromisoformat(r["startTime"].replace("Z", "+00:00")).astimezone(PT).date().isoformat()
        if day not in newest or r["createTime"] > newest[day]["createTime"]:
            newest[day] = r
    errors = []
    for day, r in sorted(newest.items(), reverse=True):
        path = folder / (day + ".json")
        if path.exists() and json.loads(path.read_text())["created"] >= r["createTime"]:
            continue
        try:
            url = r["downloadUrl"]
            parts = urlsplit(url)
            if parts.scheme != "https" or parts.hostname not in ("youtubereporting.googleapis.com","www.googleapis.com"):
                raise ValueError("host")
            resp = session.get(url, timeout=60)
            resp.raise_for_status()
            values = parse(resp.content, channel, day, kind == TYPES[1])
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(dict(created=r["createTime"], values=values), sort_keys=True))
            temp.replace(path)
        except Exception as exc:
            errors.append(day + " " + safe_error(exc))
    return ("partial " + errors[0]) if errors else ("ok" if newest else "pending")


def safe_error(exc):
    resp = getattr(exc, "response", None)
    if resp is None:
        return type(exc).__name__
    try:
        if "SERVICE_DISABLED" in resp.text or "accessNotConfigured" in resp.text:
            return "enable YouTube Reporting API"
    except Exception:
        pass
    return "HTTP " + str(resp.status_code)


def scale(series):
    # Validate raw CTR units against integer clicks on low-volume cells.
    votes = set()
    for row in series:
        for vals in row.values():
            for n, weighted in vals.values():
                if weighted is None or not weighted:
                    continue
                if weighted > n + 1e-6:
                    votes.add(1)
                elif n <= 100 and abs(weighted-round(weighted)) < .001 and round(weighted) % 100:
                    votes.add(100)
    return votes.pop() if len(votes) == 1 else None


def aggregate(pairs, factor):
    count = sum(p[0] for p in pairs)
    known = count and all(p[1] is not None for p in pairs)
    raw = sum(p[1] for p in pairs)/count if known else None
    pct = raw * factor if raw is not None and factor else (0 if raw == 0 else None)
    return {"impressions": count, "ctr_pct": round(pct, 4) if pct is not None else None,
            "ctr_raw": raw}


def collect(creds, folder, channel, videos, today):
    from google.auth.transport.requests import AuthorizedSession
    data, status = {}, {}
    start = today - dt.timedelta(days=28)
    with AuthorizedSession(creds) as session:
        for kind in TYPES:
            path = folder / channel / kind
            path.mkdir(parents=True, exist_ok=True)
            try:
                state = sync(session, kind, path, channel)
            except Exception as exc:
                state = safe_error(exc)
            days = {}
            for p in sorted(path.glob("*.json")):
                if start.isoformat() <= p.stem < today.isoformat():
                    days[p.stem] = json.loads(p.read_text())["values"]
            data[kind] = days
            status[kind] = dict(state=state, dates=list(days))
    factor = scale([day for days in data.values() for day in days.values()])
    for video in videos:
        vid = video["video_id"]
        result = {}
        for kind, days in data.items():
            keys = {k for day in days.values() for k in day.get(vid, {})}
            for key in sorted(keys):
                pairs = [d[vid][key] for d in days.values() if key in d.get(vid, {})]
                result[key] = aggregate(pairs, factor)
        if result:
            video["reach_28d"] = result
            video["reach_first_3_dates"] = first_days(data[TYPES[0]], video, factor)
    return dict(start=start.isoformat(), end=(today-dt.timedelta(days=1)).isoformat(),
                reports=status, ctr_multiplier=factor)


def render(snapshot):
    meta = snapshot.get("reach")
    if not meta:
        return []
    if meta.get("error"):
        return ["自动曝光报表暂不可用 · " + meta["error"], ""]
    lines = ["### 曝光与点击 · 最近 28 个太平洋自然日（仅已交付日期）", ""]
    for kind, label in zip(TYPES, ("总量", "来源")):
        info = meta.get("reports", {}).get(kind, {})
        dates = info.get("dates", [])
        span = f"{dates[0]} 至 {dates[-1]}，共 {len(dates)} 天" if dates else "等待数据"
        lines += [f"- {label} · {span} · {info.get('state', 'unknown')}"]
    lines += ["", "CTR 按曝光加权。缺失或单位待核实时显示 —。首三日含发布当日，需三天都有数据，并非整 72 小时。三个标题合并统计，无法按实验组拆分。", "",
              "| 视频 | 总曝光 / CTR | 推荐视频 | 浏览 | 搜索 | 首三日 |",
              "|---|---:|---:|---:|---:|---:|"]
    def cell(v):
        if not v:
            return "—"
        ctr = v["ctr_pct"]
        return str(v["impressions"]) + " / " + ("—" if ctr is None else f"{ctr:.2f}%")
    for v in snapshot["videos"]:
        r = v.get("reach_28d", {})
        if r:
            title = v["title"][:42].replace("|", "｜")
            lines.append(f"| [{title}](https://youtu.be/{v['video_id']}) | " +
                         " | ".join(cell(r.get(k)) for k in ("all","7","3","5")) + " | " + cell(v.get("reach_first_3_dates")) + " |")
    return lines + [""]


def first_days(days, video, factor):
    start = dt.datetime.fromisoformat(video["published_at"].replace("Z", "+00:00")).astimezone(PT).date()
    dates = [(start+dt.timedelta(days=i)).isoformat() for i in range(3)]
    pairs = [days.get(d, {}).get(video["video_id"], {}).get("all") for d in dates]
    return aggregate(pairs, factor) if all(pairs) else None
