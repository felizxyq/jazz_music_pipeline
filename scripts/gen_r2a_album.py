#!/usr/bin/env python3
"""
Config-driven ByteArtist Seed-Audio-1.5 (r2a) album generator.

Reads <release-dir>/tracks.json and:
  1. Slices a <=30s reference clip (default 25s) from ref_audio via ffmpeg,
     uploads it to the target ByteArtist canvas, and creates/reuses a BAFileLoad node.
  2. Copies any `source: "local"` tracks into <release-dir>/tracks/.
  3. Generates missing (or `--regenerate` specified) `source: "r2a"` tracks in batches
     using `Seed-Audio-1.5` (`audio_type: "r2a"`), downloading MP3s directly into
     <release-dir>/tracks/{track_no:02d} - {title}.mp3.
  4. Writes <release-dir>/order.txt and <release-dir>/manifest.json.

Examples:
  # Run only 2-3 probe tracks first:
  python3 scripts/gen_r2a_album.py --release-dir releases/2026-12-12_my-album --only 2,3,7

  # Run all remaining tracks:
  python3 scripts/gen_r2a_album.py --release-dir releases/2026-12-12_my-album

  # Re-roll tracks 4 and 8 after listening:
  python3 scripts/gen_r2a_album.py --release-dir releases/2026-12-12_my-album --regenerate 4,8
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def find_bin(name: str, fallbacks: list[str]) -> str:
    found = shutil.which(name)
    if found:
        return found
    for path in fallbacks:
        expanded = os.path.expanduser(path)
        if os.path.isfile(expanded) and os.access(expanded, os.X_OK):
            return expanded
    raise FileNotFoundError(f"Required binary `{name}` not found in PATH or {fallbacks}")


BA = find_bin("ba", ["~/.local/bin/ba", "~/.byteartist-cli/versions/ba/1.0.1/ba"])
FFMPEG = find_bin("ffmpeg", ["/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"])
FFPROBE = find_bin("ffprobe", ["/opt/homebrew/bin/ffprobe", "/usr/local/bin/ffprobe"])


def ba(canvas_id: str, *args: str) -> dict:
    res = subprocess.run(
        [BA, "canvas", "--canvas-id", canvas_id, *args, "--output", "json"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"ba {' '.join(args[:3])} failed (rc={res.returncode}): "
            f"{res.stderr[-500:]} {res.stdout[-500:]}"
        )
    return json.loads(res.stdout)["data"]


def find_resource_map(obj):
    if isinstance(obj, dict):
        if obj.get("resource_map"):
            return obj["resource_map"]
        obj = list(obj.values())
    if isinstance(obj, list):
        for item in obj:
            found = find_resource_map(item)
            if found:
                return found
    return None


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            FFPROBE, "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def slugify(track_no: int, title: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9]+", "_", title).strip("_") or f"track_{track_no:02d}"
    return f"{track_no:02d}_{clean}"


def track_filename(track: dict) -> str:
    ext = Path(track["path"]).suffix if track.get("source") == "local" else ".mp3"
    return f"{track['track_no']:02d} - {track['title']}{ext}"


def resolve_path(p: str) -> Path:
    path = Path(p)
    return path if path.is_absolute() else (REPO_ROOT / path)


def ensure_ref_node(cfg: dict, rel_dir: Path, manifest: dict, canvas_id: str) -> str:
    if manifest.get("ref_node_id"):
        return manifest["ref_node_id"]

    ref_src = resolve_path(cfg["ref_audio"])
    if not ref_src.exists():
        raise FileNotFoundError(f"Reference audio not found: {ref_src}")

    slice_cfg = cfg.get("ref_slice") or {"start_sec": 35, "duration_sec": 25}
    start_s = float(slice_cfg.get("start_sec", 35))
    dur_s = min(float(slice_cfg.get("duration_sec", 25)), 29.0)  # Seed-Audio-1.5 r2a max 30.2s
    fade_out_st = max(0.0, dur_s - 0.5)

    ref_dir = rel_dir / "ref"
    ref_dir.mkdir(parents=True, exist_ok=True)
    ref_mp3 = ref_dir / f"ref_slice_{int(dur_s)}s.mp3"

    subprocess.run(
        [
            FFMPEG, "-y", "-ss", str(start_s), "-t", str(dur_s),
            "-i", str(ref_src),
            "-af", f"afade=t=in:st=0:d=0.3,afade=t=out:st={fade_out_st}:d=0.5",
            "-ar", "44100", "-ac", "2", "-b:a", "192k",
            str(ref_mp3), "-loglevel", "error",
        ],
        check=True,
    )
    uploaded = ba(canvas_id, "upload", "--file", str(ref_mp3))
    ref_uri = uploaded["uri"]

    created = ba(
        canvas_id,
        "create-node",
        "--class-type", "BAFileLoad",
        "--inputs", json.dumps({"file": ref_uri}),
        "--title", f"Ref: {ref_src.stem} ({int(dur_s)}s)",
        "--pos", json.dumps([0, 1100]),
    )
    ref_node_id = created["node"]["id"]
    manifest.update({
        "ref_node_id": ref_node_id,
        "ref_uri": ref_uri,
        "ref_source": cfg["ref_audio"],
        "ref_slice": {"start_sec": start_s, "duration_sec": dur_s},
    })
    print(f"PREPARED ref node {ref_node_id} ({dur_s}s clip from {ref_src.name})", flush=True)
    return ref_node_id


def parse_track_set(raw: str | None) -> set[int] | None:
    if not raw:
        return None
    return {int(x.strip()) for x in raw.split(",") if x.strip()}


def main():
    parser = argparse.ArgumentParser(description="Generate a Seed-Audio-1.5 (r2a) album from tracks.json.")
    parser.add_argument("--release-dir", required=True, help="Release folder containing tracks.json")
    parser.add_argument("--canvas-id", default=None, help="Override canvas_id from tracks.json")
    parser.add_argument("--batch-size", type=int, default=5, help="Parallel ByteArtist tasks per batch")
    parser.add_argument("--only", default=None, help="Comma-separated track numbers to generate (e.g. 2,3,7)")
    parser.add_argument("--regenerate", default=None, help="Comma-separated track numbers to force re-roll")
    parser.add_argument("--y-offset", type=int, default=2400, help="Canvas Y anchor for new nodes")
    args = parser.parse_args()

    rel_dir = resolve_path(args.release_dir)
    cfg_path = rel_dir / "tracks.json"
    if not cfg_path.exists():
        print(f"Missing {cfg_path}", file=sys.stderr)
        sys.exit(1)

    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    canvas_id = args.canvas_id or cfg["canvas_id"]
    model = cfg.get("model", "Seed-Audio-1.5")
    audio_type = cfg.get("audio_type", "r2a")
    guardrails = cfg.get("guardrails", "")

    tracks_dir = rel_dir / "tracks"
    tracks_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = rel_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {
        "release_id": cfg.get("release_id", rel_dir.name),
        "canvas_id": canvas_id,
        "canvas_url": f"https://byteartist.bytedance.net/canvas/{canvas_id}",
        "tracks": {},
    }
    manifest.setdefault("tracks", {})

    only_set = parse_track_set(args.only)
    regen_set = parse_track_set(args.regenerate) or set()

    # 1. Stage local tracks & collect r2a worklist
    pending_r2a = []
    order_lines = []
    for t in cfg["tracks"]:
        fname = track_filename(t)
        order_lines.append(fname)
        dst = tracks_dir / fname
        if t.get("source") == "local":
            src = resolve_path(t["path"])
            if not dst.exists():
                shutil.copy2(src, dst)
                print(f"STAGED local track: {fname}", flush=True)
            continue

        tno = t["track_no"]
        if only_set is not None and tno not in only_set:
            continue
        if dst.exists() and tno not in regen_set:
            print(f"SKIP {fname} (already exists)", flush=True)
            continue
        pending_r2a.append(t)

    (rel_dir / "order.txt").write_text("\n".join(order_lines) + "\n", encoding="utf-8")

    if not pending_r2a:
        print("All requested tracks are ready in", tracks_dir)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return

    # 2. Ensure <=30s reference clip node exists on canvas
    ref_node_id = ensure_ref_node(cfg, rel_dir, manifest, canvas_id)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 3. Create canvas nodes for tracks that don't have one (or are being regenerated with new prompt)
    to_create = []
    for t in pending_r2a:
        slug = slugify(t["track_no"], t["title"])
        if slug not in manifest["tracks"] or not manifest["tracks"][slug].get("node_id") or t["track_no"] in regen_set:
            to_create.append(t)

    if to_create:
        nodes = []
        edges = []
        for idx, t in enumerate(to_create):
            tno = t["track_no"]
            nref = f"trk_{tno:02d}_{idx}"
            eref = f"e_trk_{tno:02d}_{idx}"
            full_prompt = t["prompt"].format(edge=eref)
            if guardrails and guardrails not in full_prompt:
                full_prompt = f"{full_prompt} {guardrails}"
            row, col = divmod(idx, 5)
            nodes.append({
                "ref": nref,
                "class_type": "BALLMAudio",
                "title": slugify(tno, t["title"]),
                "audio_type": audio_type,
                "inputs": {
                    "model": model,
                    "user_prompt": full_prompt,
                },
                "model_config": {"output_format": "mp3"},
                "pos": [450 + col * 420, args.y_offset + row * 480],
            })
            edges.append({
                "ref": eref,
                "source": {"node_id": ref_node_id, "slot": "file"},
                "target": {"node_ref": nref, "slot": "audio"},
            })
        applied = ba(canvas_id, "apply-workflow", "--fragment", json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False))
        ref_to_id = {n["ref"]: n["id"] for n in applied["nodes"]}
        for idx, t in enumerate(to_create):
            tno = t["track_no"]
            slug = slugify(tno, t["title"])
            nref = f"trk_{tno:02d}_{idx}"
            manifest["tracks"][slug] = {
                "track_no": tno,
                "title": t["title"],
                "node_id": ref_to_id[nref],
            }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"CREATED {len(to_create)} canvas nodes", flush=True)

    # 4. Submit & download in batches
    for start in range(0, len(pending_r2a), args.batch_size):
        chunk = pending_r2a[start : start + args.batch_size]
        submitted = []
        for t in chunk:
            slug = slugify(t["track_no"], t["title"])
            node_id = manifest["tracks"][slug]["node_id"]
            tid = ba(canvas_id, "run", "--node-ids", node_id)["task_id"]
            manifest["tracks"][slug]["task_id"] = tid
            submitted.append((t, slug, tid))
            print(f"SUBMITTED {slug} node={node_id} task={tid}", flush=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        for t, slug, tid in submitted:
            for _ in range(10):
                done = ba(canvas_id, "get-task", "--task-ids", tid, "--wait", "--view", "results")
                txt = json.dumps(done)
                if '"running"' not in txt and '"waiting"' not in txt and '"pending"' not in txt:
                    break
            full = ba(canvas_id, "get-task", "--task-ids", tid, "--view", "full")
            rmap = find_resource_map(full)
            if not rmap:
                manifest["tracks"][slug]["status"] = "fail"
                manifest["tracks"][slug]["error"] = done
                print(f"FAIL {slug} task={tid}: {json.dumps(done)[:300]}", flush=True)
                continue
            url = list(rmap.values())[0]
            dst = tracks_dir / track_filename(t)
            urllib.request.urlretrieve(url, dst)
            dur = get_duration(dst)
            manifest["tracks"][slug].update({
                "status": "ok",
                "duration_sec": dur,
                "url": url,
            })
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"OK {dst.name} dur={dur:.1f}s", flush=True)

    manifest["tracks"] = dict(sorted(manifest["tracks"].items(), key=lambda kv: kv[1]["track_no"]))
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ok_n = sum(1 for t in pending_r2a if manifest["tracks"].get(slugify(t["track_no"], t["title"]), {}).get("status") == "ok")
    print(f"DONE: {ok_n}/{len(pending_r2a)} requested tracks ok -> {tracks_dir}", flush=True)


if __name__ == "__main__":
    main()
