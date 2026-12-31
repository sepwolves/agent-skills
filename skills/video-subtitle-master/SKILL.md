---
name: video-subtitle-master
description: >-
  Specialist skill for industrial-grade video subtitle production, single-line typography, and FFmpeg burning (通用视频字幕工业级制作与防溢出排版).
  Enforces bulletproof vertical safe zones (MarginV=95 for 16:9, MarginV=430 for 9:16), single-line anti-stacking sequential splitting (8-13 chars),
  cinematic golden yellow typography (&H003CE8FF with black outline), zero video-shifting guarantees (pure transparent overlay), and automated ASS generation.
---

# 通用视频字幕工业级制作与排版技能 (Video Subtitle Master)

本技能为所有视频制作项目（横屏/竖屏短视频、历史通识、纪录片、数字人播报等）中**字幕制作、排版、安全区定位与 FFmpeg 烧录**的最高独立指导规范与自动化工具库。

彻底杜绝：
1. ❌ **多行堆叠**：严禁在屏幕上堆叠两三行大面积色块遮挡画面；
2. ❌ **画面连带位移**：严禁在调整字幕时对底层画面做挤压、加黑边或上下推移（底层画面必须 100% 绝对锁死）；
3. ❌ **底部贴脸遮挡**：严禁横竖屏字幕贴近底边被平台交互栏（抖音作者名/B站进度条）遮盖；
4. ❌ **过高侵占画面**：严禁无节制拔高字幕侵入人物胸膛、面部、桌面或核心图表。

---

## 📌 第一部分：画幅专属安全区与基准线 (Safe Zone Standards)

字幕在 FFmpeg 中必须作为**纯矢量透明浮层（Transparent Alpha Layer）**叠加渲染，**底层视频母带像素零位移、零挤压、零裁切**！

```mermaid
flowchart TD
    VideoSource["底层高保真视频母带 (100% 锁死不动)"] --> OverlayEngine["FFmpeg libass 纯透明图层合成"]
    SubSource["SRT / 台词时间轴"] --> SubSplit["单行顺延拆句算法 (8~13字)"]
    SubSplit --> AssGen["画幅专属 ASS 样式生成 (MarginV 定位)"]
    AssGen --> OverlayEngine
    OverlayEngine --> FinalVideo["🎯 终极成片：画面不动，字幕通透悬浮于黄金安全线"]
```

### 1. 📺 16:9 横屏标准（1920 × 1080）—— 黄金平衡线
* **ASS 样式参数**：`MarginV = 95`（居中对齐 `Alignment = 2`）
* **实测像素区间**：
  * **底边留白 (Distance from Bottom)**：**`101 px`**（距底约 9.3%）
  * **字高区间 (Y-Span)**：`Y = 942 px ~ 979 px`
  * **上方纯净视野**：整整 **`940 px`（90.7%）** 完全留给画面核心主体！
* **为什么定在 MarginV = 95？**：
  * **防遮挡刚刚好**：B 站、YouTube、西瓜视频全屏播放时的浮动控制条和进度条通常高 40~50px，101px 的留白让字幕稳稳浮在控制条上方，即使鼠标拖动进度条也绝对不会遮挡字幕；
  * **画面保护刚刚好**：绝不上浮侵占肯尼迪会议桌、军官胸膛或数据图表坐标轴，画面视觉呼吸感拉满。

### 2. 📱 9:16 竖屏标准（1080 × 1920）—— 移动端全盲区交互避让线
* **ASS 样式参数**：`MarginV = 430`（居中对齐 `Alignment = 2`）
* **实测像素区间**：
  * **底边留白 (Distance from Bottom)**：**`439 px`**（距底约 22.9%）
  * **字高区间 (Y-Span)**：`Y = 1431 px ~ 1481 px`
* **为什么必须定在 MarginV = 430？（彻底根治抖音底部遮挡）**：
  * **越过全套底部 UI 盲区**：旧版 `MarginV = 280`（15%）在实测中会被抖音**合集条 + 作者账号名 + 未折叠双行文案 + 音乐胶片 + 底部导航与进度条**（总计占用底部 360~420px）压住；升级至 **`MarginV = 430`** 后彻底脱离全平台底部遮挡盲区；
  * **画面协同留白**：配合单行字数锁死 ≤ 13 字与 `MarginL = 60, MarginR = 60`（避开右侧点赞、评论、收藏、转发图标），同时画面信息卡片底边控制在 `Y ≤ 1360px` 以上，字幕既不被平台遮挡，也不压住画面主体。

---

## 🎨 第二部分：电影级高对比文字视觉规范

| 维度 | 16:9 横屏规范 (1080p) | 9:16 竖屏规范 (1080p) | 视觉设计理由 |
| :--- | :--- | :--- | :--- |
| **字体 (Fontname)** | `Microsoft YaHei` (微软雅黑粗体) | `Microsoft YaHei` (微软雅黑粗体) | 极佳的屏显易读性，无衬线稳固 |
| **字号 (Fontsize)** | **`52 pt`** | **`72 pt`** | 拒绝蚂蚁小字，大而醒目，单行撑起视觉重心 |
| **主颜色 (Primary)** | **耀金流光黄色 (`&H003CE8FF`)** | **耀金流光黄色 (`&H003CE8FF`)** | 十六进制 RGB: `#FFE83C`，温暖典雅，极具通识质感 |
| **描边 (Outline)** | **纯黑实心 4.2 px (`&H00050505`)** | **纯黑实心 5.0 px (`&H00050505`)** | 彻底抗击任何高亮/复杂背景（反光/白衬衫/雪景） |
| **阴影 (Shadow)** | **立体微阴影 1.8 px (`&H90000000`)**| **立体微阴影 2.0 px (`&H90000000`)**| 增加字幕立体景深，避免生硬贴片感 |
| **字间距 (Spacing)** | `1.2 px` | `1.5 px` | 汉字微张呼吸感，杜绝字字拥挤黏连 |

---

## ⚡ 第三部分：彻底废除多行堆叠与断词的智能切词算法 (Single-Line Anti-Stacking & Token Integrity)

在所有平台中，**同一时间屏幕上永远只允许显示一行中文字幕**！同时严格区分**短视频与长视频两种不同的字数规则**：

1. **短视频 vs 长视频双轨字数标准**：
   * **短视频模式 (9:16 竖屏 / 快节奏)**：单行控制在 **8 ～ 12 字**（绝对上限不超过 14 字），节奏频密，单条停留 1.2 ~ 2.5 秒；
   * **长视频模式 (16:9 横屏 / B站 / YouTube / 深度调查)**：单行推荐 **12 ～ 18 字**（宽松上限可达 **20 ～ 22 字当量**），保护横屏宽幅视野与从句语义完整，单条停留 1.8 ~ 3.8 秒（上限 4.5 秒）。

2. **英文单词与专有名词绝对防拆红线 (English Token Integrity Rule)**：
   * **绝对不可分割**：严禁在英文单词（如 `AI`、`Agent`、`GPU`、`NVIDIA`、`DirectX`、`Blackwell`、`GeForce` 等）、数字内部截断！绝对严禁让 `a` 在上一行、`i` 在下一行；
   * **视觉当量测算**：英文字母、数字按 0.5 汉字视觉宽度计算，严禁将英文字母机械等同于 1 个汉字；
   * **安全边界探查**：切断点只能落在标点符号、空格或中英文边界，若切分点处于英文词内部必须安全跳至词边界，确保词汇整体进入前句或后句。

3. **断句优先级**：
   * 优先在句号、逗号、问号、感叹号、分号处自然切断；
   * 若无标点，根据画幅模式上限（短视频 ≤12 字，长视频 ≤18 字）在自然语法词组安全边界切为独立单行。

4. **时间轴顺延分配**：
   * 原始台词的总时长按各单行汉字当量数量在时间轴上平滑切分为连续的独立区间，前后两句话绝不重叠并存。

5. **字字对应与严禁擅自改写铁律 (Verbatim Subtitle-Voiceover Lock)**：
   * 🚫 **口播原稿为唯一事实源**：配音念出什么字，屏幕就必须显示什么字。耳听何字，眼见何字，100% 逐字对应，严禁口播与字幕“两张皮”；
   * ✂️ **单行防溢出唯一允许物理切行 (Natural Chunking)**：单行 ≤ 13 字（横屏极限 15 字，长视频按双轨上限）必须通过纯物理断行（依逗号、停顿或自然语意顺延拆分为多行）实现，**严禁通过删减定语、缩写名称或概括改写来压缩字数**；
   * 🔒 **代码层自动化断言校验**：合成前必须验证 `"".join([sub["text"] for sub in subtitles]) == re.sub(r'[^\w\u4e00-\u9fa5]', '', speech_script)`，任何一字差异必须立刻抛出异常中断渲染。

---

## 🛠️ 第四部分：标准 ASS 模板定义与 FFmpeg 压制代码

### 1. 16:9 横屏标准 ASS 样式表定义
```ass
[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: YellowCinematic16x9,Microsoft YaHei,52,&H003CE8FF,&H00000000,&H00050505,&H90000000,1,0,0,0,100,100,1.2,0,1,4.2,1.8,2,80,80,95,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
```

### 2. 9:16 竖屏标准 ASS 样式表定义
```ass
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: YellowCinematic9x16,Microsoft YaHei,72,&H003CE8FF,&H00000000,&H00050505,&H90000000,1,0,0,0,100,100,1.5,0,1,5.0,2.0,2,60,60,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
```

### 3. FFmpeg 纯透明层烧录命令 (无位移绝对保障)
```bash
# Windows 绝对路径转义规范：冒号转义为 \: ，斜杠转为 /
clean_ass=$(echo "$ass_file" | sed 's/\\/\//g' | sed 's/:/\\:/g')

# 画面 100% 锁死，仅叠加字幕透明浮层
ffmpeg -y -i input_video_nosub.mp4 -vf "ass='${clean_ass}'" -c:v libx264 -preset fast -crf 19 -c:a copy final_output.mp4
```
