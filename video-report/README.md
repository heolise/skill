# Video Report Skills

给 Codex 一支视频和一份设计规范，输出可独立打开的 HTML 总结。报告保留内容来源和章节时间戳，章节数量由视频内容决定。

## 实测示例

《全球怎么同时陷入国债危机了？》基于小Lin说在 B 站发布的视频和 734 条中文自动字幕整理。报告沿用现有 `design.md`，分成五节，章节标题旁的时间戳指向 B 站原视频。

[打开或下载完整 HTML](examples/video-summary-BV1SVkHzwEPF.html) · [B 站原视频](https://www.bilibili.com/video/BV1SVkHzwEPF/)

![HTML 视频报告预览](examples/preview.png)

## 安装

把下面这段直接发给 Codex：

> 请从 https://github.com/heolise/skill/tree/skill/video-report 将这套技能安装到当前项目的 `.agents/skills/`，一并安装 `video-content` 和 `video-report-html`，保留脚本和资源。先检查同名技能，遇到版本冲突时说明情况。完成后告诉我怎么用 `$video-report`。

HTML 渲染和本地转写使用 uv 与 Python 3.12。读 B 站字幕时使用 bilibili-cli，从视觉参考提取新设计时使用 AnyDesign，按用途检查依赖。

需要跨项目使用时，可在提示词里改为「用户级安装」。[Codex 技能目录说明](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## 技能目录

| 技能 | 用途 |
| --- | --- |
| [`$video-report`](SKILL.md) | 串起内容获取、摘要、设计选择和 HTML 验收 |
| [`$video-content`](skills/video-content/SKILL.md) | 从字幕、同集文稿或本地音视频获取可核对的内容 |
| [`$video-report-html`](skills/video-report-html/SKILL.md) | 使用 `design.md` 排版并输出 HTML |

扫码登录遇到问题时，查看 [B 站登录与空字幕](skills/video-content/SKILL.md#b-站登录与空字幕)。

## 使用

> 用 `$video-report` 总结这个视频，沿用项目里的 `design.md`，生成 HTML。〔视频链接〕

> 用 `$video-report` 总结这个视频，按附图先提取 `design.md`，再生成 HTML。〔视频链接和参考图〕

沿用现成设计时，HTML 优先放在项目现有的 `outputs/`。从视觉参考提取新设计时，`design.md` 和报告放在同一个报告目录。

## 许可证

本仓库原创代码、样式和文档使用 [MIT](../LICENSE)。外部技能、命令行工具和 Python 依赖的来源与许可证见 [THIRD_PARTY.md](../THIRD_PARTY.md)。
