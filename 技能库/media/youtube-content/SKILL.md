---
name: youtube-content
description: "用于将 YouTube 字幕转为摘要、推文串与博客文章时。"
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [YouTube, Video, Transcripts, Media]
    related_skills: []
---

# YouTube 内容工具

## 何时使用

当用户分享 YouTube URL 或视频链接、要求总结某个视频、索取字幕文本，或希望从任意 YouTube 视频中提取并重新组织内容时使用。该工具把字幕文本转换为结构化内容（章节、摘要、推文串、博客文章）。

从 YouTube 视频提取字幕文本，并将其转换为有用的格式。

## 配置

使用由 PM 准备好的 Hermes 源码检出目录中的 Python 来调用 `terminal`。`youtube` extra 声明了该辅助脚本的依赖；不要以裸 pip 或会自行发现项目的 `uv run` 向 Hermes 安装这些包。

在该检出目录中，先按 [包管理](https://hermesagent.com/docs/reference/package-management#developer-workflow) 中的隔离开发主目录设置执行，然后准备该 extra 并在运行辅助脚本前重新激活环境：

```bash
source ./activate
python -c "import pm; pm.sync_venv(['youtube'], explicit=True)"
source ./activate
python -c "import youtube_transcript_api; print(youtube_transcript_api.__file__)"
```

在 Windows 上，改用 `. .\activate.ps1` 替代 `source ./activate`。如果终端运行在另一台主机或沙箱中，请在该处使用明确隔离的辅助环境，而不要使用智能体的生产环境。下面的每条命令都要用导入检查成功的那个解释器来运行。

## 辅助脚本

`SKILL_DIR` 是包含本 SKILL.md 文件的目录。该脚本接受任意标准 YouTube URL 格式、短链接（youtu.be）、shorts、嵌入链接、直播链接，或裸的 11 位视频 ID。

```bash
# JSON output with metadata
python SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
python SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# With timestamps
python SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
python SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## 输出格式

获取字幕文本后，按用户的要求进行格式化：

- **章节**：按话题转折分组，输出带时间戳的章节列表
- **摘要**：对整段视频给出 5-10 句的简洁概述
- **章节摘要**：给出章节，并为每章附一段简短摘要
- **推文串**：Twitter/X 推文串格式 —— 编号分条，每条不超过 280 字符
- **博客文章**：包含标题、分节与关键要点的完整文章
- **引述**：带时间戳的显著引语

### 示例 —— 章节输出

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

## 工作流程

1. 使用 `terminal` 和准备好的 Python，以 `--text-only --timestamps` 参数**获取**字幕文本。
2. **校验**：确认输出内容非空且语言符合预期。若为空，则去掉 `--language` 重试，以获取任意可用字幕。若仍为空，告知用户该视频很可能已关闭字幕功能。
3. **按需分块**：若字幕文本超过约 50K 字符，切分为有重叠的块（约 40K，重叠 2K），先对各块分别摘要，再合并结果。
4. **转换**为所要求的输出格式。若用户未指定格式，默认输出摘要。
5. **核对**：在呈现之前重新阅读转换后的输出，检查其连贯性、时间戳准确性与完整性。

## 错误处理

- **字幕被禁用**：告知用户；建议其查看视频页面上是否提供字幕。
- **视频私有/不可用**：转达该错误，并请用户确认 URL。
- **无匹配语言**：去掉 `--language` 重试以获取任意可用字幕，然后向用户说明实际语言。
- **缺少依赖**：重复上文的 PM 准备与重新激活步骤，再确认该辅助脚本使用的是那个 Python。不要用 pip 修复所选用的生成环境。
