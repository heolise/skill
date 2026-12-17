# Video Report Skills

给 Codex 一支视频和一份设计规范，输出可独立打开的 HTML 总结。报告保留内容来源和章节时间戳，章节数量由视频内容决定。

## 实测示例

《全球怎么同时陷入国债危机了？》基于小Lin说在 B 站发布的视频和 734 条中文自动字幕整理。报告沿用现有 `design.md`，分成五节，章节标题旁的时间戳指向 B 站原视频。

[打开或下载完整 HTML](video-report/examples/video-summary-BV1SVkHzwEPF.html) · [B 站原视频](https://www.bilibili.com/video/BV1SVkHzwEPF/)

![HTML 视频报告预览](video-report/examples/preview.png)

## 安装

把下面这段直接发给 Codex 或支持 Skills 的 Agent：

> 请从 https://github.com/heolise/skill/tree/skill/video-report 安装这套 Codex 技能。把 `video-report/SKILL.md` 安装为全局技能 `video-report`，再把 `video-report/skills/video-content/` 和 `video-report/skills/video-report-html/` 分别完整安装为两个全局技能，保留各自的脚本和资源。先检查已有同名技能，遇到冲突时告诉我。检查 uv 和 Python 3.12，整理 B 站视频时按需安装 bilibili-cli，从截图、网站或 Figma 提取新设计时按需安装 AnyDesign。完成后告诉我怎么调用 `$video-report`。

## 技能目录

| 技能 | 用途 |
| --- | --- |
| [`$video-report`](video-report/SKILL.md) | 串起内容获取、摘要、设计选择和 HTML 验收 |
| [`$video-content`](video-report/skills/video-content/SKILL.md) | 从字幕、同集文稿或本地音视频获取可核对的内容 |
| [`$video-report-html`](video-report/skills/video-report-html/SKILL.md) | 使用 `design.md` 排版并输出 HTML |

扫码登录遇到问题时，查看 [B 站登录与空字幕](video-report/skills/video-content/SKILL.md#b-站登录与空字幕)。

## 使用

> 用 `$video-report` 总结这个视频，沿用项目里的 `design.md`，生成 HTML。〔视频链接〕

> 用 `$video-report` 总结这个视频，按附图先提取 `design.md`，再生成 HTML。〔视频链接和参考图〕

沿用现成设计时，HTML 优先放在项目现有的 `outputs/`。从视觉参考提取新设计时，`design.md` 和报告放在同一个报告目录。

## 许可证

本仓库原创代码、样式和文档使用 [MIT](LICENSE)。外部技能、命令行工具和 Python 依赖的来源与许可证见 [THIRD_PARTY.md](THIRD_PARTY.md)。
