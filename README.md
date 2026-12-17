# 灯塔回信 · Lantern Reply



https://github.com/user-attachments/assets/86c16332-eb0c-4c78-bdaa-ac5d70939dd7



夜里，一艘小船需要灯塔的回应。转动三面镜子，把船上的光送回岸边。

**[观看 18 秒玩法视频](./harbor.mp4)**　·　[直接下载 MP4](https://github.com/miaomiao-lanmiao/lantern-reply/raw/refs/heads/main/harbor.mp4)　·　[中文 SRT](./harbor.srt)　·　[English SRT](./harbor-en.srt)

![灯塔回信的操作画面与字幕分镜](./contact.jpg)

## 试玩

下载 [index.html](https://github.com/miaomiao-lanmiao/lantern-reply/raw/refs/heads/main/index.html) 存到电脑，用浏览器打开，无需安装。点击镜面或按数字键 1、2、3，观察光的去向。R 键重来。也可触屏操作，卡住时点击提示。

## 这条视频如何制作

这是原创玩法与剪辑样片，采用 AI 辅助制作。没有使用客户素材或第三方游戏画面。

- 画面由同一份可玩的 HTML 生成。脚本在三个时间点操作游戏，记录镜面、光束与灯塔的真实状态变化。
- 正片对第一次点击做局部推近，加入触点提示、双语字幕及进度条。第三次点击前留出思考时间。
- 配乐、提示音与环境声通过程序合成。三次操作分别对应 4 秒、7 秒和 12 秒的提示音。
- 输出为 1080×1920、30 fps、H.264、AAC 48 kHz。可编辑字幕单独附上。

## 本地重现

在 Windows 环境准备 Edge、Python、Playwright、NumPy、SciPy 和 FFmpeg，进入独立工作副本运行 `python cut.py`。这会重建视频、两份字幕和配乐，覆盖副本中的同名文件。网页试玩不需要这些工具。
