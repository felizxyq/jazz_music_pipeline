#!/usr/bin/env python3
"""Fetch YouTube channel + per-video metrics via Data API v3 & Analytics API v2,
merge optional YouTube Studio CSV exports (for Impressions / CTR), save daily snapshot,
and append newly discovered videos to data/video_tags.csv.

Required environment variables:
    YT_CLIENT_ID
    YT_CLIENT_SECRET
    YT_REFRESH_TOKEN
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import retention
import referrers
import reach

import pandas as pd
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SNAPSHOT_DIR = DATA_DIR / "snapshots"
STUDIO_DIR = DATA_DIR / "studio_exports"
TAGS_CSV = DATA_DIR / "video_tags.csv"

TOKEN_URI = "https://oauth2.googleapis.com/token"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]

TAG_COLUMNS = [
    "video_id",
    "title",
    "published_at",
    "series",
    "format",
    "title_strategy",
    "thumbnail_style",
    "music_style",
    "notes",
]

TRAFFIC_SOURCE_LABELS = {
    "YT_CHANNEL": "频道页",
    "SUBSCRIBER": "浏览/首页",
    "EXT_URL": "外部来源",
    "NO_LINK_OTHER": "直接或不明来源",
    "RELATED_VIDEO": "推荐视频",
    "YT_SEARCH": "YouTube 搜索",
    "YT_OTHER_PAGE": "其他 YouTube 功能",
    "PLAYLIST": "播放列表",
    "NOTIFICATION": "订阅者通知",
    "SHORTS": "Shorts 信息流",
    "END_SCREEN": "片尾画面",
}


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


def build_credentials() -> Credentials:
    load_dotenv()
    client_id = os.environ.get("YT_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YT_CLIENT_SECRET", "").strip()
    refresh_token = os.environ.get("YT_REFRESH_TOKEN", "").strip()
    missing = [
        k
        for k, v in [
            ("YT_CLIENT_ID", client_id),
            ("YT_CLIENT_SECRET", client_secret),
            ("YT_REFRESH_TOKEN", refresh_token),
        ]
        if not v
    ]
    if missing:
        print(f"ERROR: Missing env vars: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri=TOKEN_URI,
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return creds


def parse_iso_duration(duration: str) -> int:
    """Convert ISO-8601 duration (e.g. PT42M37S) into seconds."""
    if not duration:
        return 0
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", duration)
    if not m:
        return 0
    hours = int(m.group(1) or 0)
    minutes = int(m.group(2) or 0)
    seconds = int(m.group(3) or 0)
    return hours * 3600 + minutes * 60 + seconds


def fetch_channel_and_videos(yt_data) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    ch_resp = (
        yt_data.channels()
        .list(part="snippet,statistics,contentDetails", mine=True)
        .execute()
    )
    items = ch_resp.get("items", [])
    if not items:
        raise RuntimeError("No YouTube channel found for the authenticated account.")

    ch = items[0]
    channel_info = {
        "channel_id": ch["id"],
        "title": ch["snippet"]["title"],
        "published_at": ch["snippet"]["publishedAt"],
        "subscriber_count": int(ch["statistics"].get("subscriberCount", 0)),
        "view_count": int(ch["statistics"].get("viewCount", 0)),
        "video_count": int(ch["statistics"].get("videoCount", 0)),
    }
    uploads_playlist_id = ch["contentDetails"]["relatedPlaylists"]["uploads"]

    video_ids: list[str] = []
    next_page = None
    while True:
        pl_resp = (
            yt_data.playlistItems()
            .list(
                part="contentDetails",
                playlistId=uploads_playlist_id,
                maxResults=50,
                pageToken=next_page,
            )
            .execute()
        )
        for item in pl_resp.get("items", []):
            vid = item["contentDetails"].get("videoId")
            if vid:
                video_ids.append(vid)
        next_page = pl_resp.get("nextPageToken")
        if not next_page:
            break

    videos: list[dict[str, Any]] = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i : i + 50]
        v_resp = (
            yt_data.videos()
            .list(part="snippet,contentDetails,statistics,status", id=",".join(batch))
            .execute()
        )
        for v in v_resp.get("items", []):
            snip = v["snippet"]
            stats = v.get("statistics", {})
            dur_sec = parse_iso_duration(v["contentDetails"].get("duration", ""))
            videos.append(
                {
                    "video_id": v["id"],
                    "title": snip.get("title", ""),
                    "published_at": snip.get("publishedAt", ""),
                    "privacy_status": v.get("status", {}).get("privacyStatus", ""),
                    "duration_sec": dur_sec,
                    "chapter_starts_sec": retention.chapters(snip.get("description", ""), dur_sec),
                    "tags": snip.get("tags", []),
                    "thumbnail_url": snip.get("thumbnails", {})
                    .get("high", {})
                    .get("url", ""),
                    "public_views": int(stats.get("viewCount", 0)),
                    "public_likes": int(stats.get("likeCount", 0)),
                    "public_comments": int(stats.get("commentCount", 0)),
                }
            )

    return channel_info, videos


def query_analytics_by_video(
    yt_analytics, start_date: str, end_date: str
) -> dict[str, dict[str, float]]:
    metrics = (
        "views,estimatedMinutesWatched,averageViewDuration,"
        "averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost"
    )
    resp = (
        yt_analytics.reports()
        .query(
            ids="channel==MINE",
            startDate=start_date,
            endDate=end_date,
            metrics=metrics,
            dimensions="video",
            maxResults=200,
            sort="-views",
        )
        .execute()
    )
    headers = [h["name"] for h in resp.get("columnHeaders", [])]
    out: dict[str, dict[str, float]] = {}
    for row in resp.get("rows", []):
        rec = dict(zip(headers, row))
        vid = rec.pop("video")
        out[vid] = rec
    return out


def query_traffic_sources(
    yt_analytics, video_ids: list[str], start_date: str, end_date: str
) -> dict[str, dict[str, int]]:
    result: dict[str, dict[str, int]] = {}
    for vid in video_ids:
        try:
            resp = (
                yt_analytics.reports()
                .query(
                    ids="channel==MINE",
                    startDate=start_date,
                    endDate=end_date,
                    metrics="views",
                    dimensions="insightTrafficSourceType",
                    filters=f"video=={vid}",
                    sort="-views",
                )
                .execute()
            )
            sources = {}
            for row in resp.get("rows", []):
                src_code, views = row[0], int(row[1])
                sources[src_code] = views
            result[vid] = sources
        except HttpError:
            result[vid] = {}
    return result


def load_studio_csv_exports() -> dict[str, dict[str, Any]]:
    """Merge optional YouTube Studio Advanced Mode CSV exports to add Impressions & CTR."""
    STUDIO_DIR.mkdir(parents=True, exist_ok=True)
    csv_files = sorted(STUDIO_DIR.glob("*.csv"), key=lambda p: p.stat().st_mtime)
    merged: dict[str, dict[str, Any]] = {}

    def find_col(cols: list[str], candidates: list[str]) -> str | None:
        lower_map = {c.strip().lower(): c for c in cols}
        for cand in candidates:
            if cand.lower() in lower_map:
                return lower_map[cand.lower()]
        for c in cols:
            cl = c.strip().lower()
            for cand in candidates:
                if cand.lower() in cl:
                    return c
        return None

    def to_float(val: Any) -> float | None:
        if pd.isna(val):
            return None
        s = str(val).strip().replace(",", "").replace("%", "")
        if not s or s == "-":
            return None
        try:
            return float(s)
        except ValueError:
            return None

    for path in csv_files:
        try:
            df = pd.read_csv(path)
        except Exception as exc:
            print(f"WARN: Failed to read {path.name}: {exc}", file=sys.stderr)
            continue

        cols = list(df.columns)
        id_col = find_col(cols, ["Content", "Video", "内容", "视频"])
        imp_col = find_col(cols, ["Impressions", "展示次数", "缩略图展示次数"])
        ctr_col = find_col(
            cols,
            [
                "Impressions click-through rate (%)",
                "展示次数点击率 (%)",
                "缩略图点击率",
                "CTR",
            ],
        )
        uniq_col = find_col(cols, ["Unique viewers", "唯一身份观看者人数"])
        if not id_col:
            continue

        for _, row in df.iterrows():
            vid = str(row[id_col]).strip()
            if not vid or vid.lower() in ("total", "总计", "nan"):
                continue
            entry = merged.setdefault(vid, {})
            if imp_col:
                v = to_float(row[imp_col])
                if v is not None:
                    entry["impressions"] = int(v)
            if ctr_col:
                v = to_float(row[ctr_col])
                if v is not None:
                    entry["impressions_ctr_pct"] = round(v, 2)
            if uniq_col:
                v = to_float(row[uniq_col])
                if v is not None:
                    entry["unique_viewers"] = int(v)
            entry["studio_source_file"] = path.name

    return merged


def sync_video_tags_csv(videos: list[dict[str, Any]]) -> int:
    """Append newly discovered videos to data/video_tags.csv without touching existing rows."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    existing_ids: set[str] = set()
    rows: list[dict[str, str]] = []

    if TAGS_CSV.exists():
        with TAGS_CSV.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                vid = (r.get("video_id") or "").strip()
                if vid:
                    existing_ids.add(vid)
                    rows.append({col: r.get(col, "") for col in TAG_COLUMNS})

    added = 0
    for v in videos:
        vid = v["video_id"]
        if vid in existing_ids:
            continue
        fmt = "Shorts" if v["duration_sec"] and v["duration_sec"] <= 62 else "Long-form"
        rows.append(
            {
                "video_id": vid,
                "title": v["title"],
                "published_at": v["published_at"][:10],
                "series": "",
                "format": fmt,
                "title_strategy": "",
                "thumbnail_style": "",
                "music_style": "",
                "notes": "",
            }
        )
        added += 1

    with TAGS_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=TAG_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    return added


def main() -> None:
    today = dt.date.today()
    end_date = today.isoformat()
    start_7d = (today - dt.timedelta(days=7)).isoformat()

    creds = build_credentials()
    yt_data = build("youtube", "v3", credentials=creds)
    yt_analytics = build("youtubeAnalytics", "v2", credentials=creds)

    print("Fetching channel info & videos...")
    channel_info, videos = fetch_channel_and_videos(yt_data)
    channel_start = channel_info["published_at"][:10] or "2020-01-01"
    print(f"Channel: {channel_info['title']} | Videos found: {len(videos)}")

    print("Fetching lifetime & L7D YouTube Analytics...")
    lifetime_analytics = query_analytics_by_video(yt_analytics, channel_start, end_date)
    l7d_analytics = query_analytics_by_video(yt_analytics, start_7d, end_date)

    print("Fetching per-video traffic sources (top 60 recent videos)...")
    recent_vids = [v["video_id"] for v in videos[:60]]
    traffic_map = query_traffic_sources(yt_analytics, recent_vids, channel_start, end_date)

    print("Fetching first-week suggested-video sources...")
    catalog = referrers.attach(yt_analytics, yt_data, videos, dt.datetime.now(dt.timezone.utc))

    studio_csv = load_studio_csv_exports()
    if studio_csv:
        print(f"Merged Studio CSV metrics for {len(studio_csv)} videos.")

    enriched_videos = []
    for v in videos:
        vid = v["video_id"]
        if vid in recent_vids:
            v["retention_lifetime"] = retention.collect(yt_analytics, v, channel_start, end_date)
        enriched_videos.append(
            {
                **v,
                "analytics_lifetime": lifetime_analytics.get(vid, {}),
                "analytics_l7d": l7d_analytics.get(vid, {}),
                "traffic_sources_lifetime": traffic_map.get(vid, {}),
                "studio_csv": studio_csv.get(vid, {}),
            }
        )

    try:
        reach_info = reach.collect(creds, SNAPSHOT_DIR / "reach", channel_info["channel_id"],
                                   enriched_videos, dt.datetime.now(reach.PT).date())
    except Exception as exc:
        reach_info = {"error": reach.safe_error(exc)}
    print("Reach:", reach_info)
    snapshot = {
        "snapshot_date": end_date,
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "channel": channel_info,
        "videos": enriched_videos,
        "suggested_catalog": catalog,
        "reach": reach_info,
    }

    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = SNAPSHOT_DIR / f"{end_date}.json"
    out_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved snapshot: {out_path}")

    try:
        import audience_sources
        audience_sources.update(yt_data, creds, snapshot, SNAPSHOT_DIR)
    except Exception as exc:
        print("Public metadata refresh deferred:", type(exc).__name__)

    added = sync_video_tags_csv(videos)
    print(f"Synced {TAGS_CSV.name}: {added} new video(s) appended.")


if __name__ == "__main__":
    main()
