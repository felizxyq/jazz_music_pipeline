#!/usr/bin/env python3
"""
Render a 40-minute 1080p Jazz Night video matching `video-sample/jazz-night-design-sample.mp4`:
  - 0.0s -> 3.2s: Opening title plate (`VOL. 01 Jazz Night` + `JFR`)
  - 3.2s -> 5.2s: Smooth dissolve to clean plate (`JFR` + `Bergen 60°23' N 5°19' E`)
  - 3.8s -> end:  Right-side editorial italic serif track title + single delicate continuous
                  real-time audio waveform curve, smoothly fading between all 14 tracks.

Usage:
  # 15s preview first:
  python3 scripts/render_jfr_video.py \
    --release-dir releases/2026-12-12_nocturnal-urban-jazz-v1 \
    --preview 15

  # Full 40-minute 1080p MP4:
  python3 scripts/render_jfr_video.py \
    --release-dir releases/2026-12-12_nocturnal-urban-jazz-v1
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def find_bin(name: str, fallbacks: list[str]) -> str:
    found = shutil.which(name)
    if found:
        return found
    for path in fallbacks:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise FileNotFoundError(f"Required binary `{name}` not found")


FFMPEG = find_bin("ffmpeg", ["/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"])
FFPROBE = find_bin("ffprobe", ["/opt/homebrew/bin/ffprobe", "/usr/local/bin/ffprobe"])
SWIFTC = find_bin("swiftc", ["/usr/bin/swiftc"])


def parse_ts_to_sec(s: str) -> float:
    parts = [int(p) for p in s.strip().split(":")]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return 0.0


def parse_timestamps(ts_path: Path) -> list[dict]:
    chapters = []
    line_re = re.compile(r"^(\d{2}:\d{2}(?::\d{2})?)\s+(.+?)\s+\((\d{2}:\d{2}(?::\d{2})?)\)\s*$")
    for line in ts_path.read_text(encoding="utf-8").splitlines():
        m = line_re.match(line.strip())
        if not m:
            continue
        chapters.append({
            "start": parse_ts_to_sec(m.group(1)),
            "title": m.group(2).strip(),
            "duration": parse_ts_to_sec(m.group(3)),
        })
    total = len(chapters)
    for i, ch in enumerate(chapters, 1):
        ch["index"] = i
        ch["total"] = total
    return chapters


def ensure_binary() -> Path:
    swift_src = REPO_ROOT / "scripts" / "jfr_renderer.swift"
    cache_dir = Path(tempfile.gettempdir()) / "jazz_hud_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    bin_path = cache_dir / "jfr_renderer"
    if not bin_path.exists() or bin_path.stat().st_mtime < swift_src.stat().st_mtime:
        print("Compiling jfr_renderer.swift (-O)...", flush=True)
        subprocess.run(
            [
                SWIFTC, "-O", str(swift_src), "-o", str(bin_path),
                "-framework", "AppKit", "-framework", "CoreGraphics",
            ],
            check=True,
        )
    return bin_path


def main():
    parser = argparse.ArgumentParser(description="Render Jazz Night video matching jazz-night-design-sample.mp4.")
    parser.add_argument("--release-dir", required=True)
    parser.add_argument("--sample", default="video-sample/JFR-lower.mp4", help="Design sample MP4")
    parser.add_argument("--audio", default=None, help="Audio .m4a path")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--preview", type=float, default=0.0, help="If >0, render first N seconds only")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    rel_dir = Path(args.release_dir)
    if not rel_dir.is_absolute():
        rel_dir = REPO_ROOT / rel_dir

    sample_path = Path(args.sample)
    if not sample_path.is_absolute():
        sample_path = REPO_ROOT / sample_path

    audio_path = Path(args.audio) if args.audio else sorted((rel_dir / "output").glob("*.m4a"))[0]
    ts_path = rel_dir / "timestamps.txt"
    chapters = parse_timestamps(ts_path)
    if not chapters:
        raise ValueError(f"No chapters parsed from {ts_path}")

    out_dir = rel_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.out:
        out_mp4 = Path(args.out)
    else:
        suffix = f"_jfr_preview_{int(args.preview)}s" if args.preview > 0 else "_jfr"
        out_mp4 = out_dir / f"{audio_path.stem}{suffix}.mp4"

    jfr_bin = ensure_binary()
    tmp_dir = Path(tempfile.mkdtemp(prefix="jazz_jfr_"))
    try:
        intro_png = tmp_dir / "intro_plate.png"
        clean_png = tmp_dir / "clean_plate.png"
        chapters_json = tmp_dir / "chapters.json"
        pcm_raw = tmp_dir / "audio_mono_22k.pcm"

        chapters_json.write_text(json.dumps(chapters, ensure_ascii=False, indent=2), encoding="utf-8")

        # 1. Extract exact intro plate (t=0.5s) and clean plate (t=8.0s) from design sample
        subprocess.run(
            [FFMPEG, "-y", "-ss", "0.5", "-i", str(sample_path), "-frames:v", "1", str(intro_png), "-loglevel", "error"],
            check=True,
        )
        subprocess.run(
            [FFMPEG, "-y", "-ss", "8.0", "-i", str(sample_path), "-frames:v", "1", str(clean_png), "-loglevel", "error"],
            check=True,
        )

        # 2. Extract lightweight mono 22050Hz PCM
        pcm_cmd = [FFMPEG, "-y", "-i", str(audio_path)]
        if args.preview > 0:
            pcm_cmd.extend(["-t", str(args.preview)])
        pcm_cmd.extend(["-ac", "1", "-ar", "22050", "-f", "s16le", str(pcm_raw), "-loglevel", "error"])
        print("Extracting audio PCM for delicate real-time waveform...", flush=True)
        subprocess.run(pcm_cmd, check=True)

        # 3. Pipe Swift 680x220 RGBA HUD -> FFmpeg intro/clean crossfade + overlay -> VideoToolbox MP4
        hud_cmd = [
            str(jfr_bin),
            "--pcm", str(pcm_raw),
            "--chapters", str(chapters_json),
            "--fps", str(args.fps),
            "--sr", "22050",
        ]
        if args.preview > 0:
            hud_cmd.extend(["--max-sec", str(args.preview)])

        # Intro plate lasts 5.2s; clean plate crossfades in over 2.0s starting at 3.2s
        fc = (
            "[0:v]format=yuv420p[intro];"
            "[1:v]format=yuv420p[clean];"
            "[intro][clean]xfade=transition=fade:duration=2.0:offset=3.2[bg];"
            "[bg][2:v]overlay=1155:350:shortest=1,format=yuv420p[v]"
        )

        ff_cmd = [
            FFMPEG, "-y",
            "-loop", "1", "-framerate", str(args.fps), "-t", "5.2", "-i", str(intro_png),
            "-loop", "1", "-framerate", str(args.fps), "-i", str(clean_png),
            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "680x220", "-r", str(args.fps), "-i", "pipe:0",
            "-i", str(audio_path),
            "-filter_complex", fc,
            "-map", "[v]", "-map", "3:a:0",
            "-c:v", "h264_videotoolbox", "-b:v", "5000k", "-profile:v", "high",
            "-c:a", "copy",
            "-movflags", "+faststart",
            "-shortest",
        ]
        if args.preview > 0:
            ff_cmd.extend(["-t", str(args.preview)])
        ff_cmd.extend([str(out_mp4), "-loglevel", "warning"])

        print(f"Rendering {'preview' if args.preview > 0 else 'full'} 1080p JFR MP4 -> {out_mp4} ...", flush=True)
        hud_proc = subprocess.Popen(hud_cmd, stdout=subprocess.PIPE)
        ff_proc = subprocess.Popen(ff_cmd, stdin=hud_proc.stdout)
        assert hud_proc.stdout is not None
        hud_proc.stdout.close()

        ff_rc = ff_proc.wait()
        hud_rc = hud_proc.wait()
        if ff_rc != 0 or hud_rc != 0:
            raise RuntimeError(f"Render failed (ffmpeg rc={ff_rc}, hud rc={hud_rc})")

        dur = subprocess.check_output(
            [FFPROBE, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(out_mp4)],
            text=True,
        ).strip()
        size_mb = out_mp4.stat().st_size / (1024 * 1024)
        print(f"DONE! {out_mp4} ({float(dur):.1f}s, {size_mb:.1f} MB)", flush=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
