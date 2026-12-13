# JFR Studio · Jazz For Real

**Can my listening choices become reusable creative tools?**

I build jazz mixes from reference audio, generation prompts, and my own travel photographs. The part I want to keep between sessions is surprisingly small: *which few seconds made me want to hear more, and why?* JFR Studio explores how to carry that decision into the next piece of music.

[Watch the 16-second design sample](video-sample/JFR-lower.mp4) · [Explore the first release](releases/2026-12-12_nocturnal-urban-jazz-v1/README.md) · [中文项目规划](docs/TASTE-STUDIO.md)

![Jazz Night, Vol. 01 — photographed on Mount Fløyen](releases/2026-12-12_nocturnal-urban-jazz-v1/cover.jpg)

## What works today

**Vol. 01 · Jazz Night** is a 40:36 mix of 14 tracks. One local recording opens the mix. A 25-second excerpt from that recording (00:35–01:00) anchors 13 separately prompted generations. Each has a different musical role. The release archive connects the [recipes](releases/2026-12-12_nocturnal-urban-jazz-v1/tracks.json), [generation records](releases/2026-12-12_nocturnal-urban-jazz-v1/manifest.json), and [final timeline](releases/2026-12-12_nocturnal-urban-jazz-v1/timestamps.txt). The full master stays local.

| Stage | Implementation | Boundary |
|---|---|---|
| Listen and compare | [Taste profile](cases/taste-profile.md) and [experiment notes](lab/) | Manually curated qualitative evidence |
| Generate | [Python orchestration](scripts/gen_r2a_album.py) | Requires an authorized ByteArtist CLI and reference audio |
| Mix | [FFmpeg assembly](scripts/stitch_mix.py) | Loudness normalization, 4-second crossfades and chapters |
| Render | [Python](scripts/render_jfr_video.py) and [Swift](scripts/jfr_renderer.swift) | macOS renderer using plates from the first design sample |

See [production instructions](PIPELINE.md) for the existing workflow.

## The next experiment

A favorite track may be a poor generation reference. A less striking track may consistently produce interesting variations. I want to measure those outcomes separately.

The next milestone is a local listening workbench. Pick a passage, keep the listener's exact words, then reuse the passage in a controlled comparison. Every generated take should trace back to the reference, recipe, and decision that produced it. Preference learning here means retrieval and human review. No model weights have been trained.

**Planned demo** — [Groove 01](lab/groove-01.md) tests how much syncopated percussion fits a coastal jazz groove. Six candidates, two listening sessions, and a second generation round will test whether a preference transfers. Results are pending.

## Project notes

- [Music-first roadmap and acceptance criteria](docs/TASTE-STUDIO.md)
- [Experiment record template](core/templates/listening-round.md)
- [Earlier production handoff](HANDOFF.md) and [musical vocabulary](knowledge/jazz/)
