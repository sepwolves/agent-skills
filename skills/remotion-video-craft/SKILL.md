---
name: remotion-video-craft
description: >-
  Specialist skill for code-driven video creation, procedural animation, and motion graphics using Remotion (React 18 + TypeScript).
  Enforces 100% verbatim audio-subtitle sync (single-line <=13 chars, MarginV safe zones), 2.5D parallax Ken Burns camera,
  spring kinetic typography, dramatic high-impact slam stamps, newspaper scandal reveals, dual-POV split screens,
  procedural film grain atmospheres, and high-performance multi-threaded CLI rendering for 9:16 vertical and 16:9 horizontal videos.
---

# Remotion 工业级视频与动态动画制作专家 (Remotion Video Craft)

专为**小红书、抖音、微信视频号、B 站、YouTube**打造的基于 **Remotion (React 18 + TypeScript)** 的代码级、可编程式动态视频与微动效制作引擎。

当传统剪辑软件、AE 或简单 FFmpeg 平移滤镜无法满足**高频批量生成、数据驱动动态图表、毫秒级音频卡点、强物理弹簧打斗反差、或复杂 2.5D 深度视差蒙太奇**时，激活本技能。

---

## 📌 核心红线与硬性宪法 (Hard Constraints)

1. 🎙️ **口播与字幕 100% 字字对应 (Verbatim Lock)**：
   - 遵循 `GEMINI.md` 铁律，作者手写/审定终稿口播词是**唯一绝对真理源**；
   - 屏幕显示的每一个字与配音念出的每一个字必须 100% 逐字吻合，严禁两张皮；
   - 渲染前必须执行断言校验：`assert "".join([sub["text"] for sub in subtitles]) == re.sub(r'[^\w\u4e00-\u9fa5]', '', speech_script)`。
2. 📏 **单行防溢出与自然语义断行 (Natural Chunking ≤13字)**：
   - 同一瞬间屏幕上**仅允许显示一行单行字幕**，严禁双行堆叠遮挡主体；
   - 单行汉字严格锁死在 **8 ~ 13 个字**以内。长句必须按标点符号与自然气口切行为顺延单行，**严禁通过擅自删改原文字词来凑字数**。
3. 🛡️ **交互安全区基准线 (MarginV)**：
   - **9:16 竖屏（1080×1920）**：严格定为 **`MarginV = 430`**（底边距 430px / 距底约 22.9%），水平两侧预留 `MarginL=60, MarginR=60`，彻底越过抖音/小红书底部合集条、双行标题文案、胶片音乐碟片及右侧竖排互动图标；
   - **16:9 横屏（1920×1080）**：严格定为 **`MarginV = 95`**。
4. 🎨 **视觉标准与高对比度**：
   - 竖屏字号 **52pt ~ 72pt 粗黑体**（横屏 46pt ~ 52pt）；
   - 主色玉润纯白，核心关键词点亮为**耀金流光（`#FFDE59` / `#FFE83C`）**；
   - 必须配置 4~5px 实心纯黑描边与立体阴影，在浅色/深色背景上均极度清晰；
   - 背后配置半透明磨砂圆角背板（`background: rgba(10, 10, 16, 0.46)`, `backdrop-filter: blur(8px)`）。
5. ⏱️ **音频毫秒级驱动镜头时长 (Audio Duration Driving)**：
   - 分镜时长严禁人工毛估或平均等分！必须使用 `ffprobe` 精准测得实际配音音频毫秒数，按 `Math.round(sec * fps)` 动态驱动镜头切片，彻底杜绝声画漂移。
6. 🚫 **全向呼吸运镜与消灭死画 (Ken Burns Zero-Static)**：
   - 静态素材在屏幕上连续静止展示**严禁超过 1.5 秒**；
   - 必须配置余弦缓动 (Cosine Ease-in-out) 运镜矩阵（微推 1.0x➔1.08x、微拉、平移、Dolly In 3D 旋转）。

---

## 🧩 开箱即用的 10 大核心动效组件库 (Component Library)

组件均位于 `components/` 目录下，在新建项目时自动注入到 `src/components/`：

| 组件名称 | 源码文件 | 核心视觉特征与应用场景 |
| :--- | :--- | :--- |
| **SubtitleLayer** | [SubtitleLayer.tsx](./components/SubtitleLayer.tsx) | 严格遵循 MarginV=430/95 安全区，单行 ≤13 字，耀金高亮，弹簧 Pop-In 动效。 |
| **CinematicFrame** | [CinematicFrame.tsx](./components/CinematicFrame.tsx) | 双层 2.5D 视差运镜，底层景深模糊消除黑边，顶层 6 大余弦缓动运镜与 3D 微倾。 |
| **SlamStamp** | [SlamStamp.tsx](./components/SlamStamp.tsx) | 戏剧性印章强力下砸，弹性 Spring + 0~3 帧全屏白闪暴击 + 金边倾角立体阴影。 |
| **NewspaperScandal** | [NewspaperScandal.tsx](./components/NewspaperScandal.tsx) | 绝密历史档案/复古报刊头条微距展示，配纸质纹理、动态手绘红笔圈标注。 |
| **SplitDuel** | [SplitDuel.tsx](./components/SplitDuel.tsx) | 冰与火对决/古今反差双重视角分屏蒙太奇，流光分割线 + 双侧独立呼吸运镜。 |
| **CardFlock** | [CardFlock.tsx](./components/CardFlock.tsx) | 3D 卡牌层叠扇形展开动效，适用于人物群像排比、珍宝连击、涉案人员列阵。 |
| **ChapterPill** | [ChapterPill.tsx](./components/ChapterPill.tsx) | 悬浮磨砂玻璃呼吸脉冲章节胶囊徽标，呼吸黄光圆点 + 章节序数 + 核心看点。 |
| **FilmAtmosphere** | [FilmAtmosphere.tsx](./components/FilmAtmosphere.tsx) | 纯 CSS 电影质感氛围层，放映机微频闪 + 情绪调色滤镜 + 暗角晕影 + 噪点颗粒。 |
| **KineticText** | [KineticText.tsx](./components/KineticText.tsx) | 爆款排版动效：词梯级弹入、逐字弹跳、荧光马克笔扫光高亮。 |
| **DataCounter** | [DataCounter.tsx](./components/DataCounter.tsx) | 四次方缓出数字跳动看板，适用于财经涨跌幅、兵力伤亡、白银国库量化冲击。 |

---

## 🛠️ 标准 5 步工业化生产流程 (Standard SOP)

```mermaid
flowchart TD
    S1["第一步: 运行脚本脚手架<br/>python init_project.py --target ... --aspect 9:16"]
    S2["第二步: 资产落盘<br/>音频放入 public/audio/<br/>画面放入 public/images/"]
    S3["第三步: 字幕与分镜数据映射<br/>python srt_to_remotion_data.py --srt ... --script ..."]
    S4["第四步: Studio 实时调试预览<br/>npx remotion preview src/index.ts"]
    S5["第五步: CLI 高性能多线程渲染<br/>python render_video.py --entry src/index.ts --crf 18"]

    S1 --> S2 --> S3 --> S4 --> S5
```

### 第一步：一键初始化工程
在任意目标文件夹下执行初始化（自动生成完整工程与配置文件，并注入组件库）：
```bash
python .agents/skills/remotion-video-craft/scripts/init_project.py \
  --target "./my-video-project/remotion_app" \
  --aspect 9:16 \
  --fps 30
```

### 第二步：安装依赖与配置静态资源
进入生成的目录：
```bash
cd "./my-video-project/remotion_app"
npm install
```
将配音音频放入 `public/audio/voiceover.mp3`，素材图片放入 `public/images/`。

### 第三步：解析字幕并执行字字对应断言校验
```bash
python .agents/skills/remotion-video-craft/scripts/srt_to_remotion_data.py \
  --srt "subtitles.srt" \
  --script "口播文案.md" \
  --output "src/data.ts" \
  --fps 30
```

### 第四步：浏览器实时交互调试 (Studio Preview)
```bash
npx remotion preview src/index.ts
```
在浏览器打开 `http://localhost:3000`，支持拖动时间轴检查每一帧的字幕换行、重点词高亮与分镜转场。

### 第五步：CLI 硬件加速导出 MP4
```bash
python .agents/skills/remotion-video-craft/scripts/render_video.py \
  --entry src/index.ts \
  --composition MainVideo \
  --out out/final_video.mp4 \
  --concurrency 4 \
  --crf 18 \
  --gl angle
```

---

## 🏗️ 核心工程严谨性铁律 (Engineering Principles)

1. **改动前必须勘测现有工程 (Inspect Before Changing)**：
   - 检查目标目录是否已有 `package.json`、现有 `src/` 与已定义的 Compositions；
   - 优先查验本地已安装的 Remotion 版本，遵循官方最新文档，严禁未经允许强行覆盖已有工程或擅自升级依赖。
2. **严守真实可交付成片 (Real Deliverables & Smoke Testing)**：
   - 在执行高成本全片渲染前，必须先进行类型检查（`tsc --noEmit`）及单帧/短片段冒烟测试（Smoke Test）；
   - 渲染完成后必须核验输出文件的实际存在性、体积大小（> 0MB）、时长与分辨率；**严禁在未见实际产物前声称渲染成功**。
3. **严禁凭空捏造历史与素材 (Respect Source Media)**：
   - 历史、财经与通识视频中，严禁虚构引文、年代或史实，占位素材必须明确标出 `[PLACEHOLDER]`。

---

## 🎬 历史叙事 6 幕黄金规划模型 (The 6-Act Scene Plan)

为彻底消灭平铺直叙，编写分镜前必须结合 [scene_plan.md](./templates/scene_plan.md) 规划 6 幕起伏：
- **ACT 1: Hook (前置暴击)**：0.0 秒视听冲击 + 2.5 秒反常识悬念（`CinematicFrame` 微推 + `ChapterPill`）；
- **ACT 2: Context (背景铺垫)**：时代坐标与人物深层动机（`CinematicFrame` Dolly In）；
- **ACT 3: Conflict (矛盾爆发)**：利益撕裂与不可调和的矛盾（`SplitDuel` 冰与火分屏蒙太奇）；
- **ACT 4: Peak (中段高潮)**：40%~60% 黄金峰值、颠覆性真相揭晓（`SlamStamp` 印章下砸 + 全屏白闪）；
- **ACT 5: Consequence (残酷代价)**：揭开被遗忘的绝密档案与真实代价（`NewspaperScandal` 报刊视差微距）；
- **ACT 6: Closing (颠覆反思)**：颠覆认知收尾与章回连环多米诺悬念（`CardFlock` 卡牌群像或微拉闭环）。

---

## 📚 深度参考文档与模板库 (References & Templates)

- 📋 [Remotion 工业级交付与全流程质检清单](./references/production_checklist.md)：实施前、实现中、交付后三阶段质量核查清单。
- 📑 [影视级短视频分镜与时间轴规划表模板](./templates/scene_plan.md)：6 幕叙事起伏、帧时序与动效组件映射表格模板。
- 📖 [Remotion 核心概念与运行时原语](./references/remotion_core_concepts.md)：`useCurrentFrame`, `interpolate`, `spring`, `Sequence`, `Series`, `AbsoluteFill` 权威指南。
- 📐 [动效数学公式与高质感配方库](./references/animation_math_and_recipes.md)：物理弹簧参数矩阵、Ken Burns 余弦平滑公式、震颤白闪冲击力算法。
- 🎙️ [字幕与音频毫秒级锁死规范](./references/subtitle_and_audio_sync.md)：字字对应断言、单行 ≤13 字自然断行、MarginV 安全区规范。
- 💻 [CLI 命令行渲染与故障排查指南](./references/cli_rendering_and_troubleshooting.md)：多线程并发设置、Windows Chromium 沙盒与内存溢出排障。
