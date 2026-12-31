---
name: manim-math-video-pipeline
description: >-
  Standardized engineering pipeline for Bilibili math, logic, and scientific concept explainer videos:
  Zero-LaTeX lightweight Manim Community vector animations, Fish Audio (s2.1-pro-free) speech synthesis with sentence-level ffprobe timing sync,
  high-visibility yellow ASS subtitle styling, and multi-scene FFmpeg master composition.
---

# B站数理与逻辑科普短视频程序化制作管线 (Manim Math Video Pipeline)

本技能定义了在无需庞大 LaTeX 宏包的前提下，使用 **Python Manim Community + Fish Audio + FFmpeg + ASS 字幕** 快速生产**高留存、强逻辑、高画质（1080P/4K）B站硬核科普短视频**的标准工程化规范与实战工作流。

---

## 1. 核心技术栈与零 LaTeX 轻量化规范 (Zero-LaTeX Light Stack)

传统数学动画往往依赖 2~3GB 的完整 TeXLive 环境，编译缓慢且极易出现中文与符号转义报错。本管线确立**免 LaTeX 轻量化标准**：

* **底层驱动**：系统级 `libcairo2-dev` + `libpango1.0-dev` + `manimpango` 矢量文字引擎。
* **中文字体与符号**：统一指定思源黑体（`Noto Sans CJK SC` Bold），原生支持中文字符、数学运算符号（`×`, `÷`, `＝`, `＞`, `＜`, `％`）及代数表达式（`-99A`）。
* **渲染性能**：1080P/30fps 场景仅需 1~3 秒即可完成单镜渲染，二次修改自动命中缓存，渲染速度提升数十倍。

---

## 2. 爆款数理科普六幕视觉架构 (6-Act Visual Architecture)

针对概念思辨与逻辑纠错类选题，画面严禁PPT式文字罗列，必须将抽象推导转化为具象的几何动力学：

| 幕次与时长 | 叙事与心理定位 | 核心视觉动力学 (Visual Metaphors) |
| :--- | :--- | :--- |
| **第 1 幕 (0~12s)** | **反常识算账钩子** | 模拟电商/生活账单，将口误字面套入算式（如原价100元降100倍得出负数），弹出幽默微信收款通知“老板倒贴”，前3秒锁定视线。 |
| **第 2 幕 (12~29s)** | **数轴跌穿地心 (核心公式)** | 展现发光数轴与原点0，发光点从原值向左平移：降1倍清零，降2倍变负，降100倍如流星般高速撕裂并跌穿屏幕左侧，伴随剧烈震动与负数警报。 |
| **第 3 幕 (29~42s)** | **权威教材与规范定音** | 深红警示卡片标注国家规范（禁止使用“降低N倍”），展开高反差翡翠绿卡片清晰展示规范表达：减少量用百分比，剩余量用分数折算。 |
| **第 4 幕 (42~63s)** | **1 ＞ 1.5 荒谬悖论暴击** | 左右拟态卡片并列对比：左边展示口误者的“乘2”，右边展示公认的“乘1.5”；中心弹出巨大发光不等式 `1 ＞ 1.5 ？！`，加盖鲜红印章“逻辑崩塌”。 |
| **第 5 幕 (63~78s)** | **几何方块对决正解** | 上半屏“是一倍”展现两块等大方块处于水平平衡状态（A=B）；下半屏“增加一倍”展现方块堆叠翻番（A=2B），直观打破日常混淆。 |
| **第 6 幕 (78~87s)** | **收尾互动与弹幕槽点** | 呼吁转发甩给杠精，下方悬浮弹幕二选一投票卡片（“你被哪种错误逼疯过”），引爆评论区讨论。 |

---

## 3. 毫秒级音画同步工程流 (Audio-Visual Alignment SOP)

1. **语音合成与时间戳抽取**：
   - 全面停用 Edge-TTS，配音采用 **Fish Audio**（模型 `s2.1-pro-free`，默认音色 `周涛-纪录片中国` · `reference_id: 5d07e8c1a1654268882ed75c81cbcd83`），通过 `phonetic-sub-sync/scripts/decouple_engine.py` 或 `../workflows/scripts/build_voice.py` 分句合成，经 `silenceremove` + `loudnorm=I=-16:TP=-1.5:LRA=11` 后使用 `ffprobe` 精准测量各句时长。
2. **反向时间轴标定**：
   - 解析生成的 `旁白字幕.srt` 或 `words_cache.json` 中各意群的起止绝对时间戳，计算出每一幕动画的准确时长（精确到 0.1 秒）。
3. **Manim 动画时长锁死**：
   - 在 Manim 脚本中通过微调各动画分段的 `self.wait(...)`，使各独立场景 `mp4` 的时长与语音片段完全契合，误差控制在 `0.05s` 以内。

---

## 4. 高穿透力字幕规范 (ASS Subtitle Styling)

采用 ASS 矢量字幕格式压制，确保任何暗色或明亮背景下均具备极致可读性：
* **画布分辨率**：`PlayResX: 1920`, `PlayResY: 1080`
* **字体字号**：`Noto Sans CJK SC` (粗体), `Fontsize: 54`（大字醒目高穿透）
* **主色与描边**：纯正黄（`&H0000FFFF`）+ 3.8px 纯黑粗描边 + 1.5px 软投影
* **垂直边距**：底部预留 `55~65px` 舒适呼吸区，单行严格控制在 7~14 汉字（绝对上限 ≤15 字）。

---

## 5. FFmpeg 无缝合成主命令模板

```bash
# 1. 编写场景合并清单
cat << 'EOF' > concat_list.txt
file 'Scene01_Hook.mp4'
file 'Scene02_Crash.mp4'
file 'Scene03_Standard.mp4'
file 'Scene04_Paradox.mp4'
file 'Scene05_Balance.mp4'
file 'Scene06_Outro.mp4'
EOF

# 2. 音画混流与字幕烧录
ffmpeg -y -f concat -safe 0 -i concat_list.txt \
  -i voice.mp3 \
  -vf "ass=subtitles.ass" \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest \
  output_1080p.mp4
```

---

## 6. 盒模型垂直呼吸间距与字幕禁行区铁律 (Card Spacing & Subtitle Safe Zone)

针对 Manim 矢量画面中卡片重叠与字幕遮挡的惨痛教训，确立如下几何几何防重叠断言：

1. **上下卡片呼吸留白 (`buff >= 0.35`)**：
   - 上下排列的矩形卡片、横幅、对比框之间，严禁仅凭绝对坐标盲猜。必须按外轮廓边界计算：
     $$\Delta Y = Y_{\text{top2}} - Y_{\text{bottom1}} \ge 0.35 \quad (\approx 45 \sim 60\text{ 像素})$$
   - 彻底杜绝上一卡片的底边与下一卡片的顶边发生重叠穿模。
2. **底部字幕绝对禁行区 (`Y <= -2.3`)**：
   - 1080P 画布中，$Y \le -2.3$（底部约 200px 范围）为字幕专属呼吸区。
   - 所有画面图形、横幅、按钮最低边界不得越过 $Y = -2.0$，防止视觉遮挡或引发字幕堆砌感。

---

## 7. 宣发包装物料交付规范 (Publishing Kit & Cover Delivery SOP)

每个视频工程交付时，除视频成片外，必须自动同步生成标准发布包装资产，严禁将文案埋在长代码或多合一杂糅文件中：

1. **`发布文案.md` 独立清单**：
   - **5组推荐标题**：涵盖强反差爆款型、认知打假型、高考知识型、悬念型、幽默型；
   - **B站视频简介**：引言痛点 + 三连认知拆解 + 精确看点时间轴（Timestamps） + 弹幕投票引导，支持一键复制；
   - **算法推荐标签**：10~15 个精准搜索与推荐算法 Tags；
   - **纯净版口播解说词全文**：与最终音频 100% 字字对应的纯净文本。
2. **双画幅封面设计（统一对接 `bilibili-editorial-cover`）**：
   - B站永久封面规范与 CLI 渲染引擎统一见 **[`bilibili-editorial-cover`](../bilibili-editorial-cover/SKILL.md)**（暖白纸媒杂志风 `16:9 1920×1080` + `4:3 1440×1080`，**坚决不做 3:4 封面**，定稿留档 **`终版封面_16比9_横屏主封面.jpg`** / **`终版封面_4比3_移动端卡片.jpg`**）；
   - **`assets/` 关键帧图库**：由工程脚本抽取全片 6 幕分镜的 1080P 核心关键帧（`01_hook.jpg` ~ `06_outro.jpg`），随时可用。

---

## 8. 自动化闭环工作流与完工门禁 (Automated Workflow & Definition of Done)

为确保**每个视频作品的制作在无需用户额外开口索要的情况下全自动交付**，流水线必须严格遵循“成片渲染即自动打包宣发物料”的闭环机制：

### 8.1 必经自动化流水线（五步闭环工序）
1. **文案切分与 Fish Audio 录制**：按意群将 `raw_text` 用 **Fish Audio (`s2.1-pro-free`)** 分句合成 `voice.mp3`，经 `ffprobe` 实测句级时长并导出 `words_cache.json` 原子词时钟；
2. **毫秒级 ASS 生成与三道门禁质检**：生成 54pt 粗描边正黄 ASS 矢量字幕，并运行 `verify_subtitles_safety` 门禁（断言单行 ≤15字、单句停留 ≤3.2s、字幕与口播文本字符 100% 匹配）；
3. **Manim 矢量动画按镜渲染**：严格按照 `buff >= 0.35` 和 $Y \le -2.3$ 禁行区规则渲染各分镜并合并；
4. **FFmpeg 压制与关键帧抽检**：混流压制出 `[项目名]_1080P_最终成片.mp4`，并自动抽取 6 幕 1080P 关键帧至 `assets/01_hook.jpg ~ 06_outro.jpg`；
5. **⚡ 自动生成《发布文案.md》（强制自动执行动作）**：
   - 自动生成 5 组爆款备选标题（独立代码块包裹，防 Markdown 符号污染）；
   - 根据 TTS 实际时间戳自动计算并填入视频简介的精准看点章节（Timestamps）；
   - 自动生成 120 字精炼摘要、平台 Tags、置顶评论与弹幕站队投票卡片；
   - 调用 **`bilibili-editorial-cover`** 生成 `16:9` 与 `4:3` 双画幅封面（避开右下角时长角标，定稿留档 `终版封面_...`）；
   - 包含 100% 字字对应的纯净口播解说词全文。

### 8.2 工程完工验收门禁 (Definition of Done - DoD)
任何 AI 代理在向用户汇报“制作完成”时，工程目录下必须**无一例外同时存在以下产物**：
- [x] `[项目名]_1080P_最终成片.mp4` (视频成片)
- [x] `voice.mp3` + `subtitles.ass` (音画源文件)
- [x] `assets/01_hook.jpg` ~ `06_outro.jpg` (关键帧截图库)
- [x] **`发布文案.md` (全套发布资料包与双画幅封面全案)**
- [x] 在对话交互中，必须将核心标题、正文简介与封面方案**直接展示在消息正文中**，确保用户在手机端无需打开文件即可一键复制。
