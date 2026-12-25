---
name: songsee
description: "用于通过命令行生成音频语谱图与特征（mel、chroma、MFCC）时。"
version: 1.0.0
author: community
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Audio, Visualization, Spectrogram, Music, Analysis]
    homepage: https://github.com/steipete/songsee
prerequisites:
  commands: [songsee]
---

# songsee

从音频文件生成语谱图与多面板音频特征可视化图。

## 前置条件

需要 [Go](https://go.dev/doc/install)：
```bash
go install github.com/steipete/songsee/cmd/songsee@latest
```

可选：`ffmpeg`，用于 WAV/MP3 之外的格式。

## 快速开始

```bash
# Basic spectrogram
songsee track.mp3

# Save to specific file
songsee track.mp3 -o spectrogram.png

# Multi-panel visualization grid
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux

# Time slice (start at 12.5s, 8s duration)
songsee track.mp3 --start 12.5 --duration 8 -o slice.jpg

# From stdin
cat track.mp3 | songsee - --format png -o out.png
```

## 可视化类型

使用 `--viz` 并以逗号分隔多个取值：

| 类型 | 说明 |
|------|-------------|
| `spectrogram` | 标准频率语谱图 |
| `mel` | Mel 刻度语谱图 |
| `chroma` | 音级分布 |
| `hpss` | 谐波/冲击成分分离 |
| `selfsim` | 自相似矩阵 |
| `loudness` | 响度随时间变化 |
| `tempogram` | 速度估计 |
| `mfcc` | Mel 频率倒谱系数 |
| `flux` | 谱通量（起音检测） |

多个 `--viz` 类型会渲染为单张图中的网格布局。

## 常用参数

| 参数 | 说明 |
|------|-------------|
| `--viz` | 可视化类型（以逗号分隔） |
| `--style` | 调色板：`classic`、`magma`、`inferno`、`viridis`、`gray` |
| `--width` / `--height` | 输出图像尺寸 |
| `--window` / `--hop` | FFT 窗长与跳跃步长 |
| `--min-freq` / `--max-freq` | 频率范围过滤 |
| `--start` / `--duration` | 音频的时间片段 |
| `--format` | 输出格式：`jpg` 或 `png` |
| `-o` | 输出文件路径 |

## 备注

- WAV 与 MP3 可本地解码；其他格式需要 `ffmpeg`
- 输出的图像可用 `vision_analyze` 查看，以进行自动化音频分析
- 适用于比较音频输出、调试语音合成，或为音频处理流程留存文档
