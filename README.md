# sepwolves/agent-skills

精选开源的 **25 个通用生产级 Agent Skills**，覆盖 AI 图像无损去水印、网文黄金开篇、中长/短视频自动化流水线、Remotion / Manim 代码驱动动效、Fish Audio 配音与音字分流字幕，以及多平台高点击封面与增长文案。

兼容 **Agent Skills 标准**，可直接用于 Antigravity、Claude Code、Codex、OpenCode、Cursor 等主流 AI 编程/创作代理。

A curated collection of **25 production-tested Agent Skills** covering lossless Gemini/Imagen watermark removal, webnovel opening craft, automated video pipelines, Remotion/Manim procedural motion graphics, TTS phonetic-subtitle decoupling, editorial cover rendering, and viral copywriting.

---

## 快速安装 (Quick Install)

### 方式一：通过 `skills` CLI 一键安装

```bash
npx skills add sepwolves/agent-skills
```

### 方式二：手动克隆并按需拷贝

```bash
git clone https://github.com/sepwolves/agent-skills.git
```

将 `skills/` 下需要的技能目录复制到你的 Agent 技能目录：

- **项目级**：`.agents/skills/<skill-name>/`
- **Antigravity 全局**：`~/.gemini/config/skills/<skill-name>/`
- **Claude Code / 通用**：`~/.agents/skills/<skill-name>/`

---

## 环境依赖 (Prerequisites)

并非所有技能都需要完整依赖；纯方法论/文案类 Skill 零依赖开箱即用，含脚本类 Skill 按需安装：

| 依赖 | 用途 | 适用技能 |
| :--- | :--- | :--- |
| **Python 3.10+** | 运行自动化工具与渲染脚本 | 所有含 `scripts/` 的技能 |
| **pillow, numpy, opencv-python** | 逆向去水印、封面与信息卡渲染 | `gemini-watermark-remover`、`bilibili-editorial-cover`、`xhs-extreme-hook-cover`、`carousel-viral-craft`、`long-video-craft` 等 |
| **FFmpeg / ffprobe** | 音视频拼接、变速、字幕烧录与时长探测 | 视频/配音/字幕流水线类技能 |
| **`FISH_AUDIO_API_KEY` 环境变量** | Fish Audio TTS 配音合成（脚本不内置任何密钥） | `phonetic-sub-sync`、`short-video-maker`、`ai-video-shorts-maker` |
| **Node.js 18+ / Remotion** *(可选)* | React + TypeScript 代码驱动视频渲染 | `remotion-video-craft`、`remotion-history-explainer`、`obsidian-gold-motion` |
| **Manim Community** *(可选)* | 数理与逻辑科普矢量动画 | `manim-math-video-pipeline` |

> **提示**：部分 Pillow 封面/信息卡渲染脚本默认检索 Windows 常见中文字体（`C:\Windows\Fonts\...`），在 macOS / Linux 上使用前请替换为本地已安装的中文字体路径（如 Noto Sans SC / Source Han Serif）。

---

## 技能总览 (25 Skills)

### 1. 效率工具与网文写作 (Utilities & Fiction Craft)

| Skill | 简介 |
| :--- | :--- |
| [`gemini-watermark-remover`](skills/gemini-watermark-remover/SKILL.md) | 数学反向 Alpha 混合无损去除 Google Gemini / Imagen 右下角水印（多尺度四角星 + AI 角标修补） |
| [`webnovel-opening-master`](skills/webnovel-opening-master/SKILL.md) | 免费流/主流网文平台“开篇组合拳”创作与审稿诊断指南（黄金三章脚手架、去 AI 散文化、自检 10 问） |

### 2. B 站与长视频工业化管线 (Long-Form & Documentary Pipelines)

| Skill | 简介 |
| :--- | :--- |
| [`bilibili-editorial-cover`](skills/bilibili-editorial-cover/SKILL.md) | B 站专属「暖白纸媒杂志风」双比例封面规范（16:9 & 4:3）与 Pillow CLI 自动渲染器 |
| [`chinese-etymology-video-craft`](skills/chinese-etymology-video-craft/SKILL.md) | 汉语成语与字词正本清源短视频制作规范（典籍考证、防溢出竖屏字幕工具） |
| [`manim-math-video-pipeline`](skills/manim-math-video-pipeline/SKILL.md) | 无 LaTeX 轻量级 Manim Community 数理逻辑科普视频自动化管线 |
| [`video-essay-investigation-pipeline`](skills/video-essay-investigation-pipeline/SKILL.md) | 10~20 分钟深度调查与 Video Essay 全流程自动化制作管线（零漂移字幕与事实沙盘卡） |
| [`long-video-craft`](skills/long-video-craft/SKILL.md) | 16:9 长视频双模工业化框架（历史纪录片 / 知识拆解），含分段渲染、封面与知识卡脚本 |
| [`fed-chronicle-viral-craft`](skills/fed-chronicle-viral-craft/SKILL.md) | 宏观金融史短视频与多页图文实战工法（钱包去术语化、凹版漫画分镜与二元两难互动模板） |

### 3. 代码驱动动效与视频合成 (Procedural Motion & Video Assembly)

| Skill | 简介 |
| :--- | :--- |
| [`remotion-video-craft`](skills/remotion-video-craft/SKILL.md) | 基于 Remotion (React 18 + TypeScript) 的代码驱动视频引擎，含组件库、9:16/16:9 模板与渲染脚本 |
| [`remotion-history-explainer`](skills/remotion-history-explainer/SKILL.md) | 历史考据/正史辟谣 Remotion 动效短视频管线（6 大模块化场景与帧级时钟绑定） |
| [`obsidian-gold-motion`](skills/obsidian-gold-motion/SKILL.md) | 暗黑鎏金极简矢量动效（黑金线稿史诗 MG 动画）Remotion 设计令牌与流水线 |
| [`cinematic-narrative-modes`](skills/cinematic-narrative-modes/SKILL.md) | 历史短视频五大电影级视觉叙事模态（信件微距/双重视角分屏/吃瓜账单/2.5D 档案/独白） |
| [`ai-video-shorts-maker`](skills/ai-video-shorts-maker/SKILL.md) | 基于 Google Flow (Veo) 视频片段的 AI 短片双阶段自动化创作与合成流水线 |
| [`short-video-maker`](skills/short-video-maker/SKILL.md) | 通用 9:16 竖屏短视频端到端框架（五大题材预设、Ken Burns 运镜、音画合成） |

### 4. 配音、字幕与音字分流 (Voice, Subtitles & Decoupling)

| Skill | 简介 |
| :--- | :--- |
| [`phonetic-sub-sync`](skills/phonetic-sub-sync/SKILL.md) | 中文多音字“音字分流”双轨方案：配音轨同音字纠偏、字幕轨 100% 还原正字 |
| [`video-subtitle-engineering`](skills/video-subtitle-engineering/SKILL.md) | 视频字幕与意群切分工程规范（呼吸停顿、安全区、多音字校对） |
| [`video-subtitle-master`](skills/video-subtitle-master/SKILL.md) | 通用视频字幕工业级制作与 FFmpeg 烧录规范（防溢出单行顺延拆分 + 自动化 ASS 引擎） |
| [`voice-prosody-director`](skills/voice-prosody-director/SKILL.md) | Fish Audio 旁白抑扬顿挫与节奏导演（语速反差、气口留白与克制响度塑形） |

### 5. 爆款图文封面与增长文案 (Covers, Carousels & Viral Copy)

| Skill | 简介 |
| :--- | :--- |
| [`xhs-extreme-hook-cover`](skills/xhs-extreme-hook-cover/SKILL.md) | 多平台通用「极致钩子」封面制作技能（3:4 / 4:3 / 16:9），内置 Pillow 自动渲染器 |
| [`carousel-viral-craft`](skills/carousel-viral-craft/SKILL.md) | 多页滑动图文（3:4 / 9:16 Carousel）爆款工法（4 幕戏剧张力弧与模板脚本） |
| [`video-script-writer`](skills/video-script-writer/SKILL.md) | 短视频金牌编剧与口播精修（黄金 2.5s 钩子、260~285 WPM 节奏与视觉锚点） |
| [`viral-title-master`](skills/viral-title-master/SKILL.md) | 跨平台高 CTR 爆款标题与互动钩子设计（抖音/小红书/视频号/B站字数与范式） |
| [`comment-trigger-master`](skills/comment-trigger-master/SKILL.md) | 短视频结尾高质量评论触发系统（破圈流 / 严谨考据流双轨路由） |
| [`complementary-post-craft`](skills/complementary-post-craft/SKILL.md) | 视文互补去模板化正文策划（四模式轮换，拒绝复读口播与套路化清单） |
| [`douyin-seo-copywriter`](skills/douyin-seo-copywriter/SKILL.md) | 抖音精准长尾搜索词（细词 SEO）、未折叠黄金双行文案与蓝字诱导策略 |

---

## 目录结构 (Repository Layout)

```text
agent-skills/
├── LICENSE
├── README.md
└── skills/
    ├── gemini-watermark-remover/
    │   ├── SKILL.md
    │   └── scripts/gemini_watermark_remover.py
    ├── webnovel-opening-master/
    │   └── SKILL.md
    └── ... (25 skills total)
```

---

## 安全声明 (Privacy & Security)

- 本仓库已清除所有本机绝对路径、个人账号矩阵与私有配置文件。
- 涉及 TTS 的脚本统一通过环境变量 `FISH_AUDIO_API_KEY`（兼容 `FISH_API_KEY`）读取密钥，不包含任何硬编码凭证。

---

## License

[MIT](LICENSE) © 2026 sepwolves
