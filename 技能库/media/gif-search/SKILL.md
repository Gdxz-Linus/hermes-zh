---
name: gif-search
description: "用于通过 curl 与 jq 从 Tenor 检索与下载动图（GIF）时。"
version: 1.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  env_vars: [TENOR_API_KEY]
  commands: [curl, jq]
metadata:
  hermes:
    tags: [GIF, Media, Search, Tenor, API]
---

# GIF 检索（Tenor API）

使用 curl 直接通过 Tenor API 检索与下载 GIF。无需额外工具。

## 何时使用

适用于查找反应动图、创建视觉内容，以及在聊天中发送 GIF。

## 配置

在环境变量中设置你的 Tenor API 密钥（添加到 `${HERMES_HOME:-~/.hermes}/.env`）：

```bash
TENOR_API_KEY=your_key_here
```

在 https://developers.google.com/tenor/guides/quickstart 获取免费 API 密钥 —— Google Cloud Console 的 Tenor API 密钥免费，且速率限制宽松。

## 前置条件

- `curl` 与 `jq`（macOS/Linux 上均为标准配置）
- `TENOR_API_KEY` 环境变量

## 检索 GIF

```bash
# Search and get GIF URLs
curl -s "https://tenor.googleapis.com/v2/search?q=thumbs+up&limit=5&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.gif.url'

# Get smaller/preview versions
curl -s "https://tenor.googleapis.com/v2/search?q=nice+work&limit=3&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.tinygif.url'
```

## 下载 GIF

```bash
# Search and download the top result
URL=$(curl -s "https://tenor.googleapis.com/v2/search?q=celebration&limit=1&key=${TENOR_API_KEY}" | jq -r '.results[0].media_formats.gif.url')
curl -sL "$URL" -o celebration.gif
```

## 获取完整元数据

```bash
curl -s "https://tenor.googleapis.com/v2/search?q=cat&limit=3&key=${TENOR_API_KEY}" | jq '.results[] | {title: .title, url: .media_formats.gif.url, preview: .media_formats.tinygif.url, dimensions: .media_formats.gif.dims}'
```

## API 参数

| 参数 | 说明 |
|-----------|-------------|
| `q` | 检索查询词（空格需 URL 编码为 `+`） |
| `limit` | 结果数量上限（1-50，默认 20） |
| `key` | API 密钥（取自 `$TENOR_API_KEY` 环境变量） |
| `media_filter` | 格式过滤：`gif`、`tinygif`、`mp4`、`tinymp4`、`webm` |
| `contentfilter` | 安全级别：`off`、`low`、`medium`、`high` |
| `locale` | 语言：`en_US`、`es`、`fr` 等 |

## 可用的媒体格式

每个结果在 `.media_formats` 下包含多种格式：

| 格式 | 用途 |
|--------|----------|
| `gif` | 完整画质的 GIF |
| `tinygif` | 小尺寸预览 GIF |
| `mp4` | 视频版本（文件体积更小） |
| `tinymp4` | 小尺寸预览视频 |
| `webm` | WebM 视频 |
| `nanogif` | 极小的缩略图 |

## 备注

- 对查询词做 URL 编码：空格编码为 `+`，特殊字符编码为 `%XX`
- 用于在聊天中发送时，`tinygif` URL 更为轻量
- GIF URL 可直接用于 markdown：`![alt](url)`
