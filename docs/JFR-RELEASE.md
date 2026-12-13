# JFR 长视频发行

用户提供地点后，从已指定发行目录读取现有混音与时间表。按用户指定照片制作，缺图时从授权 Drive 选图。优先使用经确认的画面与标题。多个候选无法区分时请用户指明。坐标优先用已确认的拍摄点，只有地区时用公开地区参考点并在交付时注明。

## 准备
- 在本机为每期准备两张构图一致的 16:9 图。封面放 VOL. 编号、粗衬线 Jazz、斜体副标题和顶部居中 jfr.。干净底图只保留 jfr.。保留摄影原片。默认标题浅奶黄 #FFF3CC，浅背景仅轻压标题后亮度，必要时换暖黑。避免大面积黑块。
- 地名和坐标固定左下，以细阴影保证可读。曲名和波形选留白处。坐标 x、y 是 1920×1080 上 680×220 曲名区左上角。明亮天空用 dark，暗背景用 cream。
- 每期目录含 timestamps.txt、output 下唯一的混音 m4a 和 .jfr/edition.json。图片路径相对发行目录。以下为配置示例。

```json
{"title":"Jazz Soul · Vol. 02","place":"Gran Canaria","coordinates":"27°57′ N   15°36′ W","cover":".jfr/title.png","background":".jfr/background.png","ink":"dark","x":80,"y":248}
```

## 执行
在 macOS 工作分支运行以下命令，替换为实际目录。依赖 Swift、FFmpeg 和 ffprobe。先备份再覆盖每期 cover.jpg 和 output 下与混音同名的 mp4。省略 --apply 时仅在 .jfr/review.* 输出检查版。

```sh
python3 -B scripts/jfr_batch.py --apply /path/to/release-one /path/to/release-two
```

逐期处理，失败时停止。交付前抽查片头、曲名切换和片尾，确认文字无裁切、无突兀明暗块。提供视频与封面链接。禁止上传发布、删除素材、重做音乐或提交私人媒体。

每期交付英文 YouTube 标题和说明，按本期地点、曲风和画面在 edition.json 填写 youtube_title、youtube_intro、youtube_tags。批量工具从成片章节自动补齐歌单。手动渲染后运行 python3 -B scripts/jfr_youtube.py 发行目录。将 output/youtube-title.txt 和 output/youtube-description.txt 链接发给用户，便于分别复制。不要代为发布。
