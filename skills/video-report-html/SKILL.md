---
name: video-report-html
description: 将已整理的视频总结和现有 design.md 渲染为独立的响应式 HTML 阅读报告。用于视频报告流程的渲染步骤，也支持已有字幕或摘要的单独排版。
---

# 视频报告 HTML 渲染

读取用户指定的设计文件，跟随其中的色彩、字体层级、容器、间距、组件和响应式说明。用正文的含义选择信息块。来源信息在页头提供原视频链接，补充出处、取材范围及版本差异放在页尾来源区。移动端并排组件应可堆叠，正文和标题可自然换行，来源使用真实链接。

## 复用现有阅读页

若设计文件是当前项目的 AnyDesign 视频报告样式，优先使用本技能的渲染器。它支持该样式的单栏阅读面、章节号、双栏对照与色卡、折角旁注、三分支图及末尾结论流程。它从 YAML 读取颜色、间距、字体和圆角。布局骨架沿用参考阅读页，浏览器会自行匹配本地字体。若设计文件描述的是另一种视觉结构，则按该文件直接实现 HTML。

```powershell
uv run --python 3.12 --script scripts/render.py --design "<design.md>" --content "<summary.json>" --output "<报告.html>"
```

从本技能目录运行脚本，或传入脚本绝对路径。中间 JSON 用 UTF-8，存放于临时目录，结构如下：

```json
{
  "title": "视频标题",
  "intro": "一段导语，说明主题和结论",
  "video": {"author": "作者", "duration": "14 分 13 秒", "url": "https://example.org/video"},
  "source_note": "实际取材方式、覆盖范围或版本差异",
  "sources": [{"label": "字幕来源", "url": "https://example.org/subtitles"}],
  "chapters": [
    {
      "title": "章节标题",
      "paragraphs": ["一段经字幕核对的摘要。"],
      "time": {"label": "03:12", "url": "https://example.org/video?t=192"},
      "blocks": [
        {"type": "note", "title": "重要条件", "text": "说明条件与影响。"}
      ]
    }
  ]
}
```

`video` 至少填写已有元数据，本地文件可以省略 URL。`time`、`blocks`、`sources` 可省略，取材依据写在 `source_note`。单章可只有段落或只有模块。模块采用以下字段：

- `note` 或 `callout` 使用 `title`、`text`，分别呈现折角旁注或淡蓝提示。
- `compare`、`cards`、`branches`、`flow` 使用 `items` 数组，每项带 `title`、`text`。对照与色卡各两项，分支与流程各三项。对照可给模块 `title`，分支需给模块 `title`。流程的 `text` 是短标签，`title` 是强调结论。

## 验收

打开实际 HTML，至少检查一个桌面宽度和一个窄屏宽度。确认材料的中文编码、章节顺序、设计令牌、横向溢出、来源展开与链接正确。HTML 可独立打开，生成后的事实与时间戳要回查原文。中间 JSON 和临时字幕无需作为报告附件，除非用户也要求这些文件。
