# Jazz For Real · Listening Studio

在开发分支根目录运行。需要 Python 3.9+ 和 PATH 中的 ffprobe。

    python3 -B studio/server.py --root "$HOME/Documents/jazz_music_pipeline"

打开 http://127.0.0.1:8765 。--root 指向包含 releases 和 jazz 的原素材仓库。服务仅监听本机。启动时按曲目清单定位文件并计算指纹。缺失素材恢复到对应路径后重启。未实现任意目录自动搜寻。首曲默认选段仅代表历史生成参考。

播放时标记入点和出点，循环试听，填写原话保存。可为同一片段建立多个草稿。撤回保留旧记录。重开恢复最近保存的曲目与选区，未保存输入不恢复。草稿不会触发生成。导出 CURRENT.md 含私人记录，请保存到本地非同步目录。

默认数据位于 ~/Library/Application Support/JFR Studio/taste.sqlite3。停止服务用 Ctrl+C。运行测试用 python3 -B -m unittest discover -s studio -v。
