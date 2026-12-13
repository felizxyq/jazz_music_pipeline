"""Write copy-ready English YouTube fields from a finished JFR movie."""
import json
from pathlib import Path
import subprocess
import sys


def write_copy(movie, data):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_chapters", "-of", "json", movie
    ])
    chapters = json.loads(result)["chapters"]
    if not chapters:
        raise ValueError("Missing movie chapters")
    lines = []
    for chapter in chapters:
        minutes, seconds = divmod(int(float(chapter["start_time"])), 60)
        lines.append(f'{minutes:02d}:{seconds:02d} {chapter["tags"]["title"]}')
    name = data["title"].split(" · ")[0]
    place = data["place"]
    title = data.get("youtube_title") or f"{name} in {place} | Jazz for Reading, Working & Unwinding"
    intro = data.get("youtube_intro") or f"A jazz mix inspired by {place}. Put it on while you read, work or unwind."
    tags = data.get("youtube_tags", "#JazzForReal #Jazz #JazzMix")
    description = f'{intro}\n\nJazz For Real · {data["title"]}\n📍 {place}\n\nTracklist\n' + "\n".join(lines) + f"\n\n{tags}"
    fields = {"title": (title, 100), "description": (description, 5000)}
    for key, (value, limit) in fields.items():
        if not value.strip() or len(value.encode("utf-16-le")) // 2 > limit:
            raise ValueError(f"Check YouTube {key} length")
    for key, (value, _) in fields.items():
        (movie.parent / f"youtube-{key}.txt").write_text(value, encoding="utf-8")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        root = Path(arg)
        audio, = (root / "output").glob("*.m4a")
        write_copy(audio.with_suffix(".mp4"), json.loads((root / ".jfr/edition.json").read_text()))
