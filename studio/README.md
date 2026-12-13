# Jazz For Real · Listening Studio

在开发分支根目录运行。需要 Python 3.9+ 和 PATH 中的 ffprobe。

    python3 -B studio/server.py --root "$HOME/Documents/jazz_music_pipeline"

打开 http://127.0.0.1:8765 。--root 指向包含 releases 和 jazz 的原素材仓库。服务仅监听本机。启动时按曲目清单定位文件并计算指纹。缺失素材恢复到对应路径后重启。未实现任意目录自动搜寻。

直接保存整曲听感，时间可选写在原话中。每条记录可建立多个草稿。撤回保留旧记录。重开恢复最近保存的曲目，未保存输入不恢复。草稿不会触发生成。导出 CURRENT.md 含私人记录，请保存到本地非同步目录。

默认数据位于 ~/Library/Application Support/JFR Studio/taste.sqlite3。停止服务用 Ctrl+C。运行测试用 python3 -B -m unittest discover -s studio -v。

## Taste 地图

访问 http://127.0.0.1:8765/taste 。启动时只读加载 --root 下的 cases/prompts_catalog.json、lab/coverage-checklist.md 和 jazz/ 音频。资料留在原素材目录，单独克隆代码无法获得私人曲库。搜索支持中英文和多个关键词。历史说明和下一轮试验建议由编辑整理，建议不代表用户评价。仅回放已有音频，不调用生成服务。

## 本地盲听

/compare 读取数据目录下 pairs/p5-01/listen 的 A.mp3、B.mp3、key.json。使用 python3 -B studio/prepare_pair.py 目标新目录 原曲路径 新版路径 生成副本，需 FFmpeg。映射和母带仅留本机，不覆盖已有目录。准备后重启服务。选择记录按映射指纹隔离并追加到 SQLite comparisons 表，改选以最后一次为准。仅比较整首版本，不自动更新长期偏好。

本地 /palms 提供独立三选试听，读取 pairs/palm-01/listen 中 A/B/C.mp3 和 key.json。三选和双选按实验 ID 及映射指纹分开存储。
