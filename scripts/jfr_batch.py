"""Render local JFR editions from approved artwork. Run with one or more release directories."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from jfr_youtube import write_copy
from render_jfr_video import parse_timestamps

HERE = Path(__file__).resolve().parent


def run(*args):
    return sp.check_output(args, text=True).strip()


def audio_hash(path):
    return run("ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-c", "copy", "-f", "hash", "-")


def render(root, apply):
    root = root.resolve()
    config = root / ".jfr"
    data = json.loads((config / "edition.json").read_text())
    out = root / "output"
    audio, = out.glob("*.m4a")
    tracks = parse_timestamps(root / "timestamps.txt")
    duration = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                         "-of", "csv=p=0", audio))
    starts = [round(t["start"] * 1000) for t in tracks]
    ends = starts[1:] + [round(duration * 1000)]
    if not starts or starts[0] or any(a >= b for a, b in zip(starts, ends)):
        raise ValueError("Invalid chapter times")
    cover = root / data["cover"]
    bg = root / data["background"]
    movie = audio.with_suffix(".mp4")
    targets = (root / "cover.jpg", movie)
    for target in targets:
        if target.is_symlink() or target.resolve() in (cover.resolve(), bg.resolve()):
            raise ValueError("Keep source artwork separate from delivery files")
    x, y = int(data["x"]), int(data["y"])
    if not (0 <= x <= 1240 and 0 <= y <= 860):
        raise ValueError("Title outside frame")
    with tempfile.TemporaryDirectory(dir=config) as tmp:
        d = Path(tmp)
        (d / "tracks.json").write_text(json.dumps(tracks))
        with (d / "meta").open("w") as f:
            print(";FFMETADATA1", file=f)
            for t, a, b in zip(tracks, starts, ends):
                name = "".join(("\\" if c in "\\;#=" else "") + c for c in t["title"])
                print(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={a}\nEND={b}\ntitle={name}", file=f)
        run("swift", "-module-cache-path", d / "cache", HERE / "jfr_place.swift",
            data["place"], data["coordinates"], d / "place.png")
        run("swiftc", "-module-cache-path", d / "cache", "-O", HERE / "jfr_renderer.swift", "-o", d / "hud")
        ff = ["ffmpeg", "-v", "error", "-nostdin"]
        run(*ff, "-i", audio, "-ac", "1", "-ar", "22050", "-f", "s16le", d / "pcm")
        scale = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1"
        run(*ff, "-i", cover, "-vf", scale, "-frames:v", "1", "-q:v", "1", d / "cover.jpg")
        raw = ["-f", "rawvideo", "-s", "1920x1080", "-pix_fmt", "yuv420p"] if bg.suffix == ".yuv" else []
        fc = (f"[0:v]{scale}[base];[base][2:v]overlay=84:924,loop=-1:1:0,setpts=N/24/TB[bg];"
              f"[1:v]{scale},format=yuva420p,loop=132:1:0,setpts=N/24/TB,fade=out:st=3.2:d=2:alpha=1[intro];"
              "[bg][intro]overlay=eof_action=pass[b];"
              f"[b][3:v]overlay={x}:{y}:shortest=1:alpha=premultiplied[v]")
        with sp.Popen([d / "hud", "--pcm", d / "pcm", "--chapters", d / "tracks.json",
                       "--ink", data["ink"]], stdout=sp.PIPE) as hud:
            try:
                sp.run([*ff, *raw, "-r", "24", "-i", bg, "-r", "24", "-i", cover, "-i", d / "place.png",
                        "-f", "rawvideo", "-pixel_format", "rgba", "-s", "680x220", "-r", "24", "-i", "pipe:0",
                        "-i", audio, "-i", d / "meta", "-map_chapters", "5", "-metadata", "artist=Jazz For Real",
                        "-metadata", f"title={data['title']} — {data['place']}", "-filter_complex", fc,
                        "-map", "[v]", "-map", "4:a", "-c:a", "copy", "-c:v", "libx264", "-preset", "ultrafast",
                        "-crf", "16", "-g", "480", "-pix_fmt", "yuv420p", "-movflags", "+faststart", d / movie.name],
                       stdin=hud.stdout, check=True)
            finally:
                hud.stdout.close()
            if hud.wait():
                raise RuntimeError("Waveform renderer failed")
        result = d / movie.name
        info = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height,duration:chapter=start_time", "-of", "json", result))
        v = info["streams"][0]
        if ((v["width"], v["height"]) != (1920, 1080) or abs(float(v["duration"]) - duration) > 0.08
                or [round(float(c["start_time"]) * 1000) for c in info["chapters"]] != starts
                or audio_hash(audio) != audio_hash(result)):
            raise ValueError("Delivery verification failed")
        write_copy(result, data)
        targets += (out / "youtube-title.txt", out / "youtube-description.txt")
        if apply:
            backup = Path(tempfile.mkdtemp(prefix="previous.", dir=config))
            for target in targets:
                if target.exists():
                    shutil.copy2(target, backup / target.name)
            try:
                for target in targets:
                    os.replace(d / target.name, target)
            except OSError:
                for target in targets:
                    if (backup / target.name).exists():
                        shutil.copy2(backup / target.name, target)
                raise
            print("Delivered", movie, "Backup", backup)
        else:
            review = Path(tempfile.mkdtemp(prefix="review.", dir=config))
            for target in targets:
                os.replace(d / target.name, review / target.name)
            print("Review", review)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("releases", nargs="+", type=Path)
    args = parser.parse_args()
    for release in args.releases:
        render(release, args.apply)
