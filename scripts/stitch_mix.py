#!/usr/bin/env python3
"""
Reusable AI Music Seamless Mix Pipeline (Stage 1 Audio Glue)

Features:
1. Reads audio files (.mp3, .wav, .m4a, .flac, .aac) from an input folder (sorted by name, or via tracklist).
2. Trims awkward leading/trailing dead silence while preserving natural musical fade.
3. Normalizes every track to consistent perceived loudness (-14 LUFS, -1.5 dBTP) via FFmpeg 2-pass loudnorm.
4. Stitches tracks with smooth equal-power crossfades (default 4.0s).
5. Exports a ready-to-play .m4a (256k AAC) mix + a readable timestamps.txt chapter log.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg"}


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=check)


def get_duration(path: Path) -> float:
    res = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ])
    return float(res.stdout.strip())


def format_ts(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def clean_track_name(filename: str) -> str:
    stem = Path(filename).stem
    stem = re.sub(r"^\d+[\s._-]+", "", stem)
    return stem.strip() or Path(filename).stem


def preprocess_track(src: Path, dst: Path, target_lufs: float = -14.0, trim_silence: bool = True) -> float:
    """Trim dead silence (optional) and 2-pass loudnorm to unified 44.1kHz stereo WAV."""
    base_filters = []
    if trim_silence:
        # Gently trim only true dead silence at start/end (-55dB threshold) to avoid killing soft intros/outros
        base_filters.append(
            "silenceremove=start_periods=1:start_duration=0.1:start_threshold=-55dB,"
            "areverse,silenceremove=start_periods=1:start_duration=0.2:start_threshold=-55dB,areverse"
        )

    pre_chain = ",".join(base_filters) + "," if base_filters else ""

    # Pass 1: measure loudness stats
    measure_filter = f"{pre_chain}loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json"
    p1 = run_cmd([
        "ffmpeg", "-y", "-i", str(src),
        "-af", measure_filter,
        "-f", "null", "-",
    ])

    json_match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    if json_match:
        stats = json.loads(json_match.group(0))
        ln_pass2 = (
            f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:"
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true"
        )
    else:
        ln_pass2 = f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"

    full_filter = f"{pre_chain}{ln_pass2}"
    run_cmd([
        "ffmpeg", "-y", "-i", str(src),
        "-af", full_filter,
        "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le",
        str(dst),
    ])
    return get_duration(dst)


def stitch_tracks(
    processed_tracks: list[tuple[str, Path, float]],
    out_audio: Path,
    crossfade: float = 4.0,
) -> list[tuple[float, str, float]]:
    """Crossfade normalized WAV tracks sequentially and export high-quality AAC .m4a."""
    n = len(processed_tracks)
    if n == 0:
        raise ValueError("No audio tracks to stitch.")

    timestamps: list[tuple[float, str, float]] = []
    cursor = 0.0
    for idx, (label, _, dur) in enumerate(processed_tracks):
        timestamps.append((cursor, label, dur))
        if idx < n - 1:
            eff_cf = min(crossfade, dur * 0.25, processed_tracks[idx + 1][2] * 0.25)
            cursor += max(0.0, dur - eff_cf)
        else:
            cursor += dur

    cmd = ["ffmpeg", "-y"]
    for _, path, _ in processed_tracks:
        cmd.extend(["-i", str(path)])

    if n == 1:
        dur = processed_tracks[0][2]
        fc = f"[0:a]afade=t=in:st=0:d=1.5,afade=t=out:st={max(0.0, dur - 3.0):.2f}:d=3.0[out]"
    else:
        filters = []
        prev_label = "0:a"
        for i in range(1, n):
            eff_cf = min(crossfade, processed_tracks[i - 1][2] * 0.25, processed_tracks[i][2] * 0.25)
            out_label = f"cf{i}"
            filters.append(
                f"[{prev_label}][{i}:a]acrossfade=d={eff_cf:.2f}:c1=qsin:c2=qsin[{out_label}]"
            )
            prev_label = out_label
        # Gentle global intro fade-in and outro fade-out
        filters.append(
            f"[{prev_label}]afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.0, cursor - 3.5):.2f}:d=3.5[out]"
        )
        fc = ";".join(filters)

    cmd.extend([
        "-filter_complex", fc,
        "-map", "[out]",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
        str(out_audio),
    ])
    run_cmd(cmd)
    return timestamps


def collect_inputs(input_dir: Path, order_file: Path | None) -> list[Path]:
    if order_file and order_file.exists():
        paths = []
        for line in order_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            p = input_dir / line
            if p.exists():
                paths.append(p)
            else:
                print(f"[WARN] Track listed in order file not found: {line}", file=sys.stderr)
        return paths

    return sorted(
        [p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_EXTS],
        key=lambda p: p.name.lower(),
    )


def main():
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Stitch AI jazz tracks into a smooth normalized mix.")
    parser.add_argument("--input-dir", default=str(repo_root / "mix" / "input"), help="Folder with source audio files")
    parser.add_argument("--output-dir", default=str(repo_root / "mix" / "output"), help="Folder for stitched mix")
    parser.add_argument("--name", default="jazz_mix_v1", help="Base name for output files (no extension)")
    parser.add_argument("--crossfade", type=float, default=4.0, help="Crossfade duration in seconds (default: 4.0)")
    parser.add_argument("--lufs", type=float, default=-14.0, help="Target loudness in LUFS (default: -14.0)")
    parser.add_argument("--repeat", type=int, default=1, help="Repeat the sequence N times for longer playback (default: 1)")
    parser.add_argument("--no-trim", action="store_true", help="Disable dead-silence trimming")
    parser.add_argument("--order-file", default=None, help="Optional txt file listing filenames in desired order")
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    order_path = Path(args.order_file) if args.order_file else (input_dir / "order.txt")
    if not order_path.exists():
        order_path = None

    sources = collect_inputs(input_dir, order_path)
    if not sources:
        print(f"No audio files found in {input_dir}. Supported: {sorted(AUDIO_EXTS)}")
        sys.exit(1)

    print(f"Found {len(sources)} source track(s). Normalizing to {args.lufs} LUFS...")
    tmp_dir = Path(tempfile.mkdtemp(prefix="jazz_mix_"))
    try:
        normalized_once: list[tuple[str, Path, float]] = []
        for idx, src in enumerate(sources, 1):
            label = clean_track_name(src.name)
            dst = tmp_dir / f"track_{idx:03d}.wav"
            dur = preprocess_track(src, dst, target_lufs=args.lufs, trim_silence=not args.no_trim)
            print(f"  [{idx}/{len(sources)}] {src.name} -> {format_ts(dur)}")
            normalized_once.append((label, dst, dur))

        sequence = []
        for r in range(max(1, args.repeat)):
            for label, path, dur in normalized_once:
                display = label if args.repeat == 1 else f"{label} (Cycle {r + 1})"
                sequence.append((display, path, dur))

        out_audio = output_dir / f"{args.name}.m4a"
        out_ts = output_dir / f"{args.name}_timestamps.txt"

        print(f"Stitching {len(sequence)} segment(s) with {args.crossfade}s equal-power crossfade...")
        timestamps = stitch_tracks(sequence, out_audio, crossfade=args.crossfade)
        total_dur = get_duration(out_audio)

        lines = [
            f"# {args.name}",
            f"# Total Duration: {format_ts(total_dur)} | Tracks: {len(sequence)} | Crossfade: {args.crossfade}s | Loudness: {args.lufs} LUFS",
            "",
        ]
        for start_s, label, dur in timestamps:
            lines.append(f"{format_ts(start_s)}  {label}  ({format_ts(dur)})")
        out_ts.write_text("\n".join(lines) + "\n", encoding="utf-8")

        print(f"\nDone!\n  Audio:      {out_audio}\n  Timestamps: {out_ts}\n  Total Time: {format_ts(total_dur)}")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
