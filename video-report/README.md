# Video Report Skills

Give Codex a video and a design spec, and get a standalone HTML summary. Reports keep content sources and chapter timestamps, and the number of chapters depends on the video content.

## Example

"How did the whole world fall into a debt crisis at the same time?" — compiled from a Xiaolin Shu (小Lin说) video on Bilibili and 734 Chinese auto-generated subtitles. The report follows the existing `design.md`, is split into five sections, and the timestamps next to section titles link to the original Bilibili video.

[Open or download the full HTML](examples/video-summary-BV1SVkHzwEPF.html) · [Original Bilibili video](https://www.bilibili.com/video/BV1SVkHzwEPF/)

![HTML video report preview](examples/preview.png)

## Installation

Send the following to Codex:

> Please install this skill set from https://github.com/heolise/skill/tree/skill/video-report into the current project's `.agents/skills/`, including both `video-content` and `video-report-html`, and keep the scripts and assets. Check for skills with the same name first and explain any version conflicts. When done, tell me how to use `$video-report`.

HTML rendering and local transcription use uv and Python 3.12. Reading Bilibili subtitles uses bilibili-cli, and extracting new designs from visual references uses AnyDesign; check dependencies by use case.

To use across projects, change the prompt to "user-level installation". [Codex skill directory docs](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## Skill directory

| Skill | Purpose |
| --- | --- |
| [`$video-report`](SKILL.md) | Orchestrates content fetching, summarization, design selection, and HTML acceptance |
| [`$video-content`](skills/video-content/SKILL.md) | Gets verifiable content from subtitles, transcripts of the same episode, or local audio/video |
| [`$video-report-html`](skills/video-report-html/SKILL.md) | Typesets and outputs HTML using `design.md` |
