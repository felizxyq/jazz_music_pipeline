# Release: Jazz For Real · Vol. 01 (Nocturnal Urban Jazz)

- **总时长**: `40:36`（14 首，`-14.0 LUFS`，4s 等功率交叉淡入淡出）
- **首曲 & 声学锚点**: `jazz/cosy-blue-jazz-memory/잔잔한 서곡.m4a`（截取 `00:35 ~ 01:00` 25s 片段作为 `Seed-Audio-1.5` `r2a` 参考）
- **ByteArtist 画布**: [jazz_music_test](https://byteartist.bytedance.net/canvas/649925039113684494)
- **封面摄影**: Mount Fløyen, Bergen, Norway（`60°23' N 5°19' E`），作者实拍
- **视觉规范**: `video-sample/JFR-lower.mp4`（顶部小写 `jfr.` + 开场 `VOL. 01 Jazz Night` 溶出 → 左下角坐标 + 右侧 `Baskerville-Italic` 曲名 & 单条细白实时音频曲线）
- **本地交付文件**（已 `.gitignore`）：
  - 40 分钟成片视频：`output/nocturnal_urban_jazz_40min_v1_jfr_lower.mp4`（1080p 24fps, 855 MB）
  - 40 分钟音频母带：`output/nocturnal_urban_jazz_40min_v1.m4a`（256k AAC, 75 MB）

## YouTube 简介（最终发布版）

```text
Somewhere on Mount Fløyen, overlooking Bergen, Norway, as night slowly settled in.

I took this photograph during my trip to Norway. There's something about the quiet of a room, the distant city lights and the warmth of candles that makes me want to put on some jazz.

So here we are.

A little music for late-night reading, working, unwinding, or simply doing nothing.

Jazz For Real · Vol. 01

📍 Bergen, Norway
📷 Photography by me
🎧 Headphones recommended

Tracklist
00:00 — Gentle Prelude
03:00 — Blue Hour Window
05:38 — Red Wine Pocket
08:34 — Empty Streetlights
11:27 — Midnight Ice
14:23 — Late Train Home
17:16 — Quiet Confession
20:08 — Rain on the Balcony
23:02 — Velvet Bridge
25:57 — Neon Afterglow
28:52 — Warm Brass Memory
31:47 — Dusk to Midnight
34:42 — Still Awake at 2AM
37:37 — Fading City Lights

About Jazz For Real

A collection of jazz playlists paired with photographs I've taken around the world.

Real places. Different moods. Always jazz.

#LateNightJazz #RelaxingJazz #JazzMusic #Norway #BackgroundMusic
```

## 复现命令

```bash
# 1. 重抽指定单曲（例如第 4、8 首）：
python3 scripts/gen_r2a_album.py \
  --release-dir releases/2026-12-12_nocturnal-urban-jazz-v1 \
  --regenerate 4,8

# 2. 重新拼接音频：
python3 scripts/stitch_mix.py \
  --input-dir releases/2026-12-12_nocturnal-urban-jazz-v1/tracks \
  --output-dir releases/2026-12-12_nocturnal-urban-jazz-v1/output \
  --order-file releases/2026-12-12_nocturnal-urban-jazz-v1/order.txt \
  --name nocturnal_urban_jazz_40min_v1

# 3. 重新渲染 1080p jfr. 视频：
python3 scripts/render_jfr_video.py \
  --release-dir releases/2026-12-12_nocturnal-urban-jazz-v1 \
  --sample video-sample/JFR-lower.mp4 \
  --out releases/2026-12-12_nocturnal-urban-jazz-v1/output/nocturnal_urban_jazz_40min_v1_jfr_lower.mp4
```
