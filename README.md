# Video Report Skills

给 Codex 一支视频和一份设计规范，输出可独立打开的 HTML 总结。报告保留内容来源和可用的章节时间戳，章节数量由视频内容决定。

## 包含的技能

| 技能 | 用途 |
| --- | --- |
| [`$video-report`](skills/video-report/SKILL.md) | 串起内容获取、摘要、设计选择和 HTML 验收 |
| [`$video-content`](skills/video-content/SKILL.md) | 从字幕、同集文稿或本地音视频获取可核对的内容 |
| [`$video-report-html`](skills/video-report-html/SKILL.md) | 使用 `design.md` 排版并输出 HTML |

## 安装

下面以 Windows PowerShell 为例。将三个技能目录复制到 Codex 的全局技能目录。

```powershell
git clone --branch skill https://github.com/heolise/skill.git video-report-skills
Set-Location video-report-skills

$skillsDir = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.codex/skills'
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null

foreach ($skill in 'video-report', 'video-content', 'video-report-html') {
  $target = Join-Path $skillsDir $skill
  if (Test-Path -LiteralPath $target) {
    Write-Warning "已有技能 $target，请保留自己的版本或手动更新。"
    continue
  }
  Copy-Item -LiteralPath (Join-Path 'skills' $skill) -Destination $target -Recurse
}
```

- HTML 渲染和本地转写使用 [uv](https://docs.astral.sh/uv/getting-started/installation/) 与 Python 3.12 运行，uv 会为脚本准备依赖。
- 读取 B 站字幕时，单独安装 [bilibili-cli](https://github.com/jackwener/bilibili-cli)，可用 `uv tool install bilibili-cli`。可按上游说明为 Codex 安装对应的技能说明。用 `bili status --yaml` 检查登录；需要扫码时跟随 [视频内容技能的登录说明](skills/video-content/SKILL.md#b-站登录与空字幕)。
- 从截图、参考网页或 Figma 提取新设计时，单独安装 [AnyDesign](https://github.com/uxKero/anydesign)。手头已有 `design.md` 时，可以直接用它排版。

## 使用

> 用 `$video-report` 总结这个视频，沿用项目里的 `design.md`，生成 HTML。〔视频链接〕

> 用 `$video-report` 总结这个视频，按附图先提取 `design.md`，再生成 HTML。〔视频链接和参考图〕

沿用现成设计时，HTML 优先放在项目现有的 `outputs/`。从视觉参考提取新设计时，`design.md` 和报告放在同一个报告目录。

## 许可证

本仓库原创代码、样式和文档使用 [MIT](LICENSE)。外部技能、命令行工具和 Python 依赖的来源与许可证见 [THIRD_PARTY.md](THIRD_PARTY.md)。
