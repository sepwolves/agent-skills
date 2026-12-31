---
name: remotion-history-explainer
description: >-
  Remotion-driven programmatic motion explainer video pipeline for history, fact-checking, and cultural myth debunking (历史考据/正史辟谣/宗法制度动效短视频).
  Enforces frame-precise TTS-to-component event binding, the 6 modular React scenes (Rumor Stamp, Ancient Highlight, Lineage Tree, Character Archival Card, Mood-Shift Inversion, Outro Takeaway), dynamic BGM volume ducking, anti-blank screen camelCase schema rules, standalone SRT/ASS subtitle exports, and pure vector anti-tofu cover typography.
---

# Remotion 历史考据与知识辟谣动效视频制作工法 (Remotion History Explainer Pipeline)

专为**正史考据、制度梳理、历史谣言辟谣与文化认知翻案类**短视频（9:16 竖屏 1080×1920，30fps）打造的全流程 Remotion 代码级动效工程指南。

彻底取缔“平庸风景背景画 + 简单平移缩放（Ken Burns）”的疲态幻灯片解说，通过**可复用的 React 模块化场景、毫秒级音频时钟驱动、宣纸水墨质感、动态 SVG 连线与震撼的情绪反转色温倒置**，打造高完播、高互动的现代知识动效大片。

---

## 📌 第一部分：竖屏视觉基调与安全区规范 (Visual Archetype & Safe Zones)

### 1. 抖音/小红书/视频号 9:16 严苛安全区
竖屏画布尺寸为 **`1080 × 1920`**，帧率锁定 **`30 fps`**。四周平台 UI 遮挡极重，所有核心视觉卡片必须收拢在核心视觉舞台：
* **顶部安全留白**：`160px`（避开平台搜索框、关注栏与状态栏，仅放置常驻进度条与正史徽标）；
* **右侧安全留白**：`160px`（避开抖音/小红书点赞、评论、收藏、转发的右侧功能按键列）；
* **底部安全留白**：`460px`（避开账号昵称、两行视频描述、音乐旋转碟片与进度条）；
* **字幕安全锚点**：字幕图层固定在 `bottom: 480px`（垂直中心位于 $y \approx 1500 \sim 1520$），外层 padding 设为 `paddingLeft: 60px, paddingRight: 160px`。

### 2. 古典考据视觉调色盘 (Paper & Vermilion Palette)
* **宣纸底色 (Warm Rice Paper)**：`#F4EFE6`（或微透暖米色 `#FAF6EE`），叠加透明度 `0.08 ~ 0.15` 的宣纸噪点或微缩放动态晕染，保持每一帧都有“微呼吸感”；
* **主文本墨黑 (Soot Black)**：`#1E1C1A`（次级辅助文字 `#3A332C`，典籍出处 `#8C7A6B`）；
* **辟谣朱砂红 (Cinnabar Vermilion)**：`#B22C2C` / `#B91C1C`（用于印章、进度条、关键结论与警告边框）；
* **耀金警示色 (Imperial Gold)**：`#C59B27` / `#D97706`（用于副标题高亮底条、重要爵位标识）；
* **反转曜石黑 (Obsidian Tone)**：`#181A1F` / `#0F172A`（用于第五幕悲剧真相/残酷制度反差的全局色温倒置）。

---

## 📌 第二部分：六大模块化场景组件规范 (The 6 Modular Scene Blueprints)

将口播文案按情绪起伏与认知递进，拆分为 6 类通用 React 组件，实现“数据与视图彻底解耦”：

| 幕次 | 情感节奏 | 推荐场景组件 | 核心动效与视听设计 |
| :--- | :--- | :--- | :--- |
| **第 1 幕 (0~8s)** | 认知颠覆·破题 | `RumorStampScene` | 居中大字谣言卡片 + `spring()` 朱砂红“纯属瞎扯”方印 12° 倾斜重击砸下 + 画面 $\pm 8\text{px}$ 瞬时微震 + 真实印章音效 |
| **第 2 幕 (8~35s)** | 正史考据·实锤 | `AncientHighlightScene` | 仿古线装折页卡片展出《全唐文》《实录》出处 + `interpolate()` 动态朱砂红荧光笔横向扫掠划线 + “正史实录”印章浮盖 |
| **第 3 幕 (35~70s)** | 宗法世系·树状图 | `LineageTreeScene` | “谁大谁优先”金牌破空入场 + 父节点卡片 + SVG 动态路径连线 (`strokeDashoffset` 延伸) + 孪生子卡片顺位继位展开 |
| **第 4 幕 (70~100s)** | 档案对比·名人破壁 | `CharacterCardScene` | 熟脸名人（如永琪、李显、高欢）档案卡斜向切入 + 典雅阴影 + 手写体朱砂红椭圆圈出关键角色拉近距离 |
| **第 5 幕 (100~130s)** | 悲剧真相·色温反转 | `MoodShiftDataScene` | **全片视觉最高潮**：背景由暖宣纸 30 帧平滑倒置为冷曜石黑 (`#181A1F`)，文字转白，警示红框，依次亮起夭折与难产真实史料 |
| **第 6 幕 (130~160s)** | 利益余波·留白引导 | `OutroCardScene` | 背景平滑回暖，弹出大结局讽刺性大瓜/金句 + 底部评论区二元伦理困境引导 |

---

## 📌 第三部分：音频时钟与数据总线铁律 (Frame-Precise Audio-Data Binding)

### 1. 致命避坑：双命名兼容器（防全片空白与字幕消失）
> [!CAUTION]
> **全片无画面、无字幕事故根因**：
> 在 Python 导出 `data.ts` 时，若仅输出了下划线键名（`start_frame` / `end_frame`），而 React / TypeScript 组件解构校验的是小驼峰（`startFrame` / `endFrame`），判定结果全部为 `undefined`，导致每个场景组件与字幕层全部被跳过，**全片 100% 出现“只有背景和顶部进度条，画面与字幕空无一人”的重大事故**！

**规约规范**：数据总线导出脚本必须显式输出**双命名兼容器**：
```typescript
export interface SceneMeta {
  sceneIndex: number;
  sceneId: string;
  sceneName: string;
  startFrame: number;
  endFrame: number;
  durationFrames: number;
  startSec: number;
  endSec: number;
  // 必须同时保留下划线兼容键
  start_frame: number;
  end_frame: number;
  duration_frames: number;
  start_sec: number;
  end_sec: number;
}
```

### 2. 子句原子化与气口生成工作流 (Clause-Level Stitching)
1. **唯一指定 TTS 引擎**：全面停用 Edge-TTS，统一使用 **Fish Audio**（模型 `s2.1-pro-free`，API: `https://api.fish.audio/v1/tts`）。常用音色：`周涛-纪录片中国`（`reference_id: 5d07e8c1a1654268882ed75c81cbcd83`，正史考据/沉稳叙事首选）或 `译制片女声`（`reference_id: 9ec97d84b4d24902bf30d8259ceac1a1`，女性传记/温润叙事首选）；
2. **原子化分句生成**：不要整段扔进 TTS！把解说词按论点切分为 20~25 个子句原子；
3. **多音字音字分流**：TTS 口播文本与字幕显示文本严格解耦（如台词“十二石口粮”，TTS 输入“十二担口粮”，字幕维持“十二石口粮”）；
4. **生理气口缝合 (FFmpeg apad)**：
   ```python
   # 给每个音频切片末尾追加 0.2 ~ 0.35s 自然生理呼吸垫
   filter_complex.append(f"[{i}:a]apad=pad_dur={pause_after}[a{i}];")
   ```
5. **回测真实物理时长**：用 `ffprobe` 读取缝合后的 `voiceover.mp3` 绝对时长，换算得到总帧数 `TOTAL_DURATION_FRAMES = round(duration * 30)`。

### 3. 独立双轨字幕全自动导出 (`.srt` & `.ass`)
每次生成音频与数据时，必须同时在工程根目录导出两份独立的标准字幕文件：
* `[视频名].srt`：UTF-8 编码，标准时间轴 `00:00:00,000 --> 00:00:00,000`；
* `[视频名].ass`：带 `MarginV=480`、`Fontsize=50`、思源黑体样式的标准双语/单语 ASS 文件。

---

## 📌 第四部分：动态 BGM 包络与混音工程 (Dynamic Audio Enveloping)

严肃历史与正史辟谣视频，严禁使用轻佻无力的单调古筝！唯一指定风骨稳健、打击乐节拍清晰的民族交响/正史配乐（如岳飞/将门古风激昂曲）。

在 `MainVideo.tsx` 中必须实现代码级音频音量包络（Ducking）：
```tsx
// 动态 BGM 音量包络
let bgmVolume = 0.14;
if (frame < 30) {
  bgmVolume = interpolate(frame, [0, 30], [0, 0.14], { extrapolateRight: 'clamp' });
} else if (frame >= darkStart && frame < darkStart + 30) {
  // 进入悲剧反转幕：BGM 迅速衰减下潜，突出死因数据的压迫感与沉重感
  bgmVolume = interpolate(frame, [darkStart, darkStart + 30], [0.14, 0.04], { extrapolateRight: 'clamp' });
} else if (frame >= darkStart + 30 && frame < darkEnd - 30) {
  bgmVolume = 0.04;
} else if (frame >= darkEnd - 30 && frame < darkEnd) {
  // 反转结束：BGM 回升起势
  bgmVolume = interpolate(frame, [darkEnd - 30, darkEnd], [0.04, 0.16], { extrapolateRight: 'clamp' });
} else if (frame >= TOTAL_DURATION_FRAMES - 45) {
  // 片尾淡出
  bgmVolume = interpolate(frame, [TOTAL_DURATION_FRAMES - 45, TOTAL_DURATION_FRAMES], [0.16, 0], { extrapolateRight: 'clamp' });
}
```

---

## 📌 第五部分：3:4 封面设计与防乱码/防遮挡铁律 (Anti-Tofu Cover SOP)

### 1. 乱码方框（Tofu ☒）根治法则
> [!WARNING]
> Windows 字体（思源宋体、微软雅黑等）常缺乏特殊 Unicode 符号（如 `✦`、`★`、`①`、`②`、`③`），在 Pillow 绘制时会自动退化为极其难看的“乱码框框叉叉（☒ ☒）”！

**铁律执行规范**：
1. **杜绝特殊 Unicode 字符**：严禁在 `draw.text` 中写入 `✦` 或带圈数字；
2. **纯矢量几何绘制装饰**：
   - 顶部徽章装饰：使用 `draw.polygon` 绘制矢量立体小菱形；
   - 看点序号标识：使用 `draw.rounded_rectangle` 绘制朱砂红圆角胶囊底衬，内部填充标准等宽 ASCII 数字 `01`、`02`、`03`；
3. **图层微调与避让**：
   - 倾斜方印（如“纯属瞎扯”）必须浮盖在卡片右上角（如 `x: 680, y: 560`），严禁盖住副标题金底条末尾的文字。

---

## 📌 第六部分：自动化质量门禁与压制部署 (Pre-Flight Verification & Render)

严禁在未抽帧的情况下直接耗时渲染全片！必须严格执行以下四步发布门禁：

```mermaid
flowchart LR
    Step1["1. 数据与音频合成<br/>rebuild_precise_audio_and_subs.py"] --> Step2["2. 关键帧抽检<br/>remotion still 多场景验屏"]
    Step2 --> Step3["3. 视觉门禁审查<br/>(查字幕/查卡片/查色温)"]
    Step3 --> Step4["4. 多核全量压制<br/>npx remotion render"]
```

### 1. 抽检命令模板
```bash
# 检查第 1 幕辟谣印章 (约 220 帧)
npx remotion still src/index.ts <CompositionId> test_frame_220.png --frame=220

# 检查第 3 幕宗法世系树 (约 1500~1700 帧)
npx remotion still src/index.ts <CompositionId> test_frame_1500.png --frame=1500

# 检查第 5 幕暗色调情绪反转 (约 3400 帧)
npx remotion still src/index.ts <CompositionId> test_frame_3400.png --frame=3400
```

### 2. 高效并发渲染参数
```bash
npx remotion render src/index.ts <CompositionId> "../[视频输出名称].mp4" \
  --concurrency=6 \
  --pixel-format=yuv420p \
  --codec=h264 \
  --crf=19 \
  --gl=angle
```

---

## 📌 第七部分：随片自动交付清单 (Deliverables Checklist)
每一次视频制作完成后，流水线必须一次性交付以下产物：
1. 🎬 **成片**：`[标题].mp4`（1080×1920，H.264 + AAC，码率约 1.4~1.8 Mbps）；
2. 📜 **独立字幕**：`[标题].srt` 与 `[标题].ass`；
3. 🖼️ **3:4 封面**：`封面_3x4.png`（1080×1440，矢量数字，无乱码方框，无压字）；
4. 📖 **纯净解说词**：`口播演说词.md`；
5. 📋 **发布全案**：`发布文案.md`（包含 5 组爆款标题、移动端双行黄金简介、带话题 Tags 完整简介、作者置顶第一评种子）。
   - **标题单条一键复制铁律 (Single-Title Text Block Rule)**：**5 组备选爆款标题必须【每一条单独使用独立的 ````text ... ```` 代码块严格包裹】**，严禁把所有标题打包塞进同一个代码块，严禁在代码块内带 `1. 2. 3.` 序号！确保创作者在手机端/电脑端单按右上角“复制”按钮，即可一秒取用单条标题直接粘贴发布。
