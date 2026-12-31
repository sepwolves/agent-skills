---
name: obsidian-gold-motion
description: >-
  Programmatic Remotion/React + SVG/Canvas dark-gold minimalist glowing vector motion graphics video pipeline (暗黑鎏金极简矢量动效 / 黑金线稿史诗传记 MG 动画 / 武则天同款黑金动效风格). Generates cinematic 16:9 or 9:16 videos featuring obsidian void backgrounds, molten gold glowing typography, neon wireframe metaphors, 3D perspective grids, and ambient silk wave particles—supporting both pure BGM beat-synced kinetic mode and narration + subtitle hybrid mode. Activate when the user mentions "obsidian-gold-motion", "暗黑鎏金", "黑金线稿动效", "武则天同款", or asks to create minimalist dark-gold glowing historical biography, dynasty chronicle, institutional explainer, or epic storytelling MG videos.
---

# 暗黑鎏金矢量动效视频流水线 (`obsidian-gold-motion`)

> 中文简称：**暗黑鎏金矢量动效**（源自武则天《政启开元，治宏贞观》同款纯代码黑金线稿 MG 史诗风）

无需实拍素材、无需 AI 抽卡生图，完全通过 **Remotion + React + SVG + 发光滤镜** 以代码驱动生成高清晰度（1080p / 30fps 或 60fps）的极简暗黑鎏金史诗动效视频。

可复用设计令牌与基础组件源码见：[references/design-tokens-and-components.md](./references/design-tokens-and-components.md)。

---

## 1. 风格定位与适用场景 (Style Archetype & Scope)

与暖宣纸辟谣考据风（`remotion-history-explainer`）明确区分：

| 维度 | `remotion-history-explainer`（宣纸朱砂） | `obsidian-gold-motion`（暗黑鎏金） |
| :--- | :--- | :--- |
| 视觉底色 | 暖宣纸 `#F4EFE6` + 朱砂红印章 | 曜石黑 `#080504` + 熔金霓虹线稿 |
| 情感基调 | 正史考据、严谨辟谣、宗法拆解 | 史诗传记、王朝兴衰、制度宏大叙事 |
| 画面隐喻 | 仿古书页、印章砸屏、世系连线 | 极简剪影、镜头光斑、3D 网格、经纬球、丰碑 |
| 默认画幅 | 9:16 竖屏（知识口播） | **16:9 横屏（电影感默认）**，同时支持 9:16 竖屏 |
| 默认音轨 | AI 口播 + 字幕 + BGM 闪避 | **纯强节奏 BGM 卡点无旁白**，同时支持配音混编 |

### 支持画幅与安全区
- **16:9 横屏电影版（默认）**：`1920 × 1080`，`30 fps`（高流畅可选 `60 fps`）。左右留白 `120px`，上下留白 `90px`。
- **9:16 竖屏社媒版**：`1080 × 1920`，`30 fps`。顶部留白 `160px`，右侧留白 `160px`（避让点赞栏），底部留白 `460px`（避让昵称与简介）。

---

## 2. 暗黑鎏金视觉体系 (Visual & Color Spec)

| 语义角色 | 色值 / 规范 | 用途 |
| :--- | :--- | :--- |
| **曜石黑底 (Canvas Void)** | `#080504` / `#050302` | 全片背景底色，拒绝死纯灰 |
| **余烬径向微光 (Ember Vignette)** | 常态 `#2A0E06` / 高潮 `#3D1105` | 随情绪起伏缓慢呼吸的中心暗红橙径向光晕 |
| **熔金渐变 (Molten Gold)** | `#FFF0C8` → `#FFB85C` → `#E86F1F` | 主标题、核心汉字、进度条、高光爆发 |
| **霓虹线稿 (Wireframe Stroke)** | `#FF9A45` ~ `#FFD494` (`strokeWidth: 1.5–2.5`, `round`) | 剪影、阶梯、器物、地图、丰碑极简描边 |
| **绯红警示 (Crimson Accent)** | `#FF421F` / `#D92B11` | 争议指控（如“毒妇”“弑女”）、红眸、冲突切割波、酷吏/危机高亮 |
| **暖象牙正文字 (Ivory / Champagne)** | `#F0DFC8` / `#C4A88A` | 副标题、史实注释、时间轴年份 |

### 字体规范
- **主标题 / 英雄单字**：衬线宋体优先：`"Source Han Serif SC", "Noto Serif SC", "Songti SC", "STSong", "SimSun", serif`，高字重 (`700–900`)，适度拉开字距 (`letter-spacing: 0.06em ~ 0.14em`)。
- **数据 / 年份 / 注释**：衬线体或等宽数字 (`font-variant-numeric: tabular-nums`)，避免跳数时水平抖动。

### 常驻氛围层 (`AmbientSilkField`)
全片底层必须铺设**确定性帧驱动**的动态氛围层，保证每一帧都具有呼吸感（严禁使用 `Math.random()`，防止多核渲染闪烁）：
- `4–6` 条低透明度（`0.06–0.18`）缓慢流动的暗金正弦波丝带；
- `25–45` 枚漂浮的空心几何微粒（`△`、`□`、`○` 及微光尘点），使用固定种子与正余弦函数计算位移。

---

## 3. 十二大黑金隐喻分镜组件库 (12 Modular Metaphor Scenes)

将任意历史/商业/人物主题拆解为 **10–15 个分镜**，从以下 12 种视觉隐喻原型中按叙事功能选取组合：

| # | 组件名 | 适用叙事节点 | 核心画面与动效隐喻 |
| :---: | :--- | :--- | :--- |
| 1 | `SilhouetteFlareScene` | 开场破题 / 结尾落版 | 极简冕旒或人物侧面线稿 + 红眸微光 → 金色圆环扩散 + 横向镜头光斑 (`AnamorphicLensFlare`) 爆发定格 |
| 2 | `AscensionPedestalScene` | 晋升登顶 / 掌权崛起 | 阶梯底座逐级抬升 + 垂直光柱贯通 + 背后圆形光环扩张 + 下方群像图标依次浮现 |
| 3 | `OrbitTimelineScene` | 关键年份推进 / 多阶段过渡 | 碎片三角环围绕核心大字高速旋转聚合，底部编年时间轴节点随节拍逐一点亮 |
| 4 | `CoreEmblemMorphScene` | 改制 / 称帝 / 造字破局 | 核心金环托起巨字；或绯红波纹横斩旧称；或多元素合体变形（如 `日` + `月` + `空` → `曌`） |
| 5 | `TunnelVortexScene` | 打破铁律 / 制度穿越 | 多层同心圆环沿纵深轴持续放大拉进，中心叠加红金核心光晕与短金句 |
| 6 | `ChaosToOrderTextScene` | 改革破局 / 统一秩序 | 错落倾斜、大小不一的文字矩阵经 `spring()` 整齐归位发光，旧格局/世家标签同步淡出 |
| 7 | `PerspectiveGridMetricScene` | 国力飙升 / 人口经济成就 | 3D 灭点透视地面网格向镜头流动 + 线框行进图标 + 等宽动态跳数与渐变进度条（如 `380万户 → 615万户`） |
| 8 | `SymmetryMechanismScene` | 制度设计 / 言路与监督 | 中心圆盘机构展开，两侧标尺摆动对齐，演化为整齐对称的平衡天平阵列 |
| 9 | `ChessboardPlacementScene` | 用人之道 / 战略博弈 | 3D 透视棋盘清除旧暗子 → 顶部线框巨手降落 → 逐格点亮关键人物/策略圆子 |
| 10 | `FrontierWaveGlobeScene` | 拓土守边 / 全球布局 | 发光正弦山脉与烽火台逐一点亮，随后镜头拉远收拢进 3D 线框经纬地球 |
| 11 | `CrucibleFlameCloudScene` | 酷吏暗面 / 危机与争议 | 几何跳动火焰托起线框器皿（如“瓮”），危机/争议关键词自上方坠入熔炉高亮 |
| 12 | `DynastyCarouselAndMonumentScene` | 历史定位 / 终局留白 | 朝代长河快速轮播定格 `1 / N` → 单体图标拉远铺成矩阵群像 → 发光丰碑（如无字碑）静默留白 → 衔接剪影落版 |

---

## 4. 叙事结构与双音轨模式 (Pacing & Audio Modes)

### 四幕史诗节奏（标准时长 90–120s，每镜 4–10s）
1. **第一幕 · 悬念破题与英雄定妆 (0–10s)**：用极端反差/争议切入，红字痛点 → 光斑爆发亮出主角。
2. **第二幕 · 崛起历程与制度革新 (10–60s)**：时间轴攀升 + 改制徽章 + 破局字阵 + 数据透视网格 + 棋盘落子 + 经纬拓土。
3. **第三幕 · 争议暗面与历史转折 (60–80s)**：色温向深红微偏，使用熔炉词云、政变/退位意象与消散粒子呈现复杂性与宿命感。
4. **第四幕 · 历史坐标与终局留白 (80–120s)**：长河轮播定格唯一坐标 → 群像阵列 → 无字丰碑 → 回到主角剪影完成首尾闭环。

### 双音轨模式
- **Mode A · 纯 BGM 卡点无旁白（默认，对齐参考片）**
  - 无口播人声，极度克制画面文字：**主标题 ≤ 8 字，副标题/注释 ≤ 18 字**。
  - 所有切镜、光斑爆发、数据定格对齐 BGM 的 BPM 节拍网格（使用 `bpmToFrame()` 量化帧数）。
  - 可选叠加轻量音效：重低音下潜（Sub-bass Hit）、金属嗡鸣/钟磬（Chime）、转场呼啸（Whoosh）。
- **Mode B · 沉稳配音 + BGM + 字幕混编**
  - 使用子句级 **Fish Audio**（模型 `s2.1-pro-free`，默认音色 `周涛-纪录片中国` · `reference_id: 5d07e8c1a1654268882ed75c81cbcd83`；女声 `译制片女声` · `reference_id: 9ec97d84b4d24902bf30d8259ceac1a1`）生成旁白并执行多音字音字分流 + `silenceremove` + `loudnorm=I=-16:TP=-1.5:LRA=11`（配合 `phonetic-sub-sync`）。
  - BGM 动态音量闪避：旁白时 `0.10–0.14`，高潮/转场无人声处回升至 `0.24–0.32`，片尾 45 帧平滑淡出。
  - 独立导出 `.srt` 与 `.ass` 字幕文件；数据总线同时保留小驼峰（`startFrame`/`endFrame`）与下划线（`start_frame`/`end_frame`）双兼容键。

---

## 5. 标准化制作与验收流程 (5-Step Production & QA Pipeline)

1. **确认 4 个输入参数**：
   - 选题对象（人物 / 王朝 / 事件 / 品牌）
   - 画幅比例（`16:9` 默认 或 `9:16`）
   - 音轨模式（Mode A 纯 BGM 卡点 或 Mode B 配音混编）
   - 目标时长（推荐 `90–120s`，或精简 `45–60s`）
2. **编写分镜数据总线 (`storyboard.ts`)**：
   - 按四幕结构把每一个节拍映射至 12 个隐喻组件之一，明确 `startFrame` / `endFrame`（及兼容下划线键）、主文案、副文案与视觉参数。
3. **搭建 Remotion 工程**：
   - 复用 [references/design-tokens-and-components.md](./references/design-tokens-and-components.md) 中的 `OBSIDIAN_GOLD_TOKENS`、`SvgGlowDefs`、`AmbientSilkField`、`AnamorphicLensFlare`、`PerspectiveGridFloor` 与节拍工具函数。
4. **关键帧预检门禁 (Pre-Flight Still Gate)**：
   - **严禁未抽帧直接渲染整片！** 至少抽取 4–6 张代表帧检查：
     ```bash
     npx remotion still src/index.ts MainVideo still_01_opening.png --frame=150
     npx remotion still src/index.ts MainVideo still_02_matrix.png --frame=1050
     npx remotion still src/index.ts MainVideo still_03_grid.png --frame=1350
     npx remotion still src/index.ts MainVideo still_04_climax.png --frame=2000
     npx remotion still src/index.ts MainVideo still_05_finale.png --frame=3100
     ```
   - 逐帧排查：① **生僻字缺字豆腐块（`□`，如 `曌`、`匦`、`谄`、`燮`）**；② 发光滤镜是否裁切出硬边方框；③ 文案是否越出安全区或重叠；④ 字幕/数值跳动是否稳定对齐。
5. **全量压制与交付**：
   ```bash
   npx remotion render src/index.ts MainVideo "output.mp4" \
     --concurrency=6 \
     --pixel-format=yuv420p \
     --codec=h264 \
     --crf=18 \
     --gl=angle
   ```
   - 随片交付：① 高清 MP4 成片；② 高对比黑金封面（16:9 或 3:4 PNG）；③ 发布文案（标题 + 简介 + 标签，Mode B 附带 `.srt` / `.ass`）。

---

## 6. 避坑铁律 (Performance & Rendering Guardrails)

1. **禁止对海量粒子套用 SVG `feGaussianBlur`**：40+ 个粒子全部挂高斯模糊滤镜会导致 Remotion 渲染速度暴跌数倍甚至内存溢出。微粒保持纯透明度绘制（或改用 Canvas 2D），SVG 发光滤镜仅用于主角剪影、徽章圆环与核心大字。
2. **生僻汉字必须先验字形**：像 `曌`、`匦`、`鞫`、`羑` 等历史专字在部分 Windows 字体中可能缺失变成 `□`。抽帧发现缺字时，优先切换至完整字符集字体（如 `SimSun-ExtB` / `Noto Serif CJK SC`），或直接用多元素拼字 / 自定义 SVG Path 绘制。
3. **禁止使用非确定性随机数**：Remotion 并发渲染时每帧独立求值，任何 `Math.random()` 都会导致背景微粒和丝带逐帧乱跳闪烁。一律使用索引驱动的确定性伪随机函数或正余弦组合。
4. **帧率与分辨率底线**：成片一律导出 `>= 1080p` 且 `30 fps`（或 `60 fps`），严禁导出 15fps 低帧率导致光斑与滚动网格产生卡顿感。
5. **SVG 滤镜防裁切**：给 `<filter>` 显式设置 `x="-50%" y="-50%" width="200%" height="200%"`（`filterUnits="objectBoundingBox"`），避免发光光晕被矩形边界截断。
