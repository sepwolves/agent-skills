---
name: video-essay-investigation-pipeline
description: >-
  Standardized end-to-end engineering pipeline for deep documentary, investigative journalism, and Video Essay productions (10-20 minutes):
  WordBoundary native token clustering for 100% drift-free subtitles, semantic shot script binding for millisecond-precise camera switching,
  programmatic high-density 1080P factual sandbox cards, Ken Burns dynamic camera motions, optional BGM mixing or pure voiceover workflow, tight 70-85px visual-subtitle layout geometry, Bilibili 16:9 & 4:3 cover design,
  and automated one-click publishing deliverables.
---

# 深度调查与 Video Essay 视频全流程自动化制作管线 (Video Essay Investigation Pipeline)

本规范确立了在无需昂贵剪辑软件的前提下，利用 **Python + Fish Audio + PIL / Matplotlib + FFmpeg** 全自动生产 **10 ~ 20 分钟中长视频深度调查（Video Essay）与硬核事实核查（Fact-Check）纪录片** 的完整工程化标准与踩坑防御铁律。

---

## 1. 核心架构与工程全景 (Pipeline Architecture)

中长视频（10~15 分钟）与 1 分钟短视频最大的区别在于：**信息密度衰减与视听疲劳**。如果画面素材贫乏或音画脱节，观众会在前 2 分钟内迅速流失。本管线通过“五维一体”架构实现工业化高品质交付：

```mermaid
flowchart TD
    A["原始调查长文案 (3,000~5,000字)"] --> B["六幕视听分镜脚本与台词映射"]
    B --> C1["视觉工程：真实图档 + 程序化生成1080P沙盘卡片 (20+资产)"]
    B --> C2["听觉工程：Fish Audio 纪录片男声 + 句级 ffprobe 实测 / words_cache.json"]
    C2 --> D1["语义台词绑定：每镜严格按句首句末毫秒级起止锁定 (杜绝均分时长)"]
    C2 --> D2["词级聚类字幕：整词聚类切分 8~14 字 (杜绝跨词腰斩，0漂移门禁)"]
    C1 --> E["FFmpeg 并行多线程渲染 21 个分镜动效 (Ken Burns 呼吸运镜)"]
    D1 --> E
    E --> F["视频轨无缝 Concat 拼接"]
    C2 --> G["终极混流：人声 + 可选主题BGM + ASS 黄黑大字幕烧录"]
    F --> G
    D2 --> G
    G --> H["1080P 最终成片 (.mp4)"]
    H --> I["自动宣发门禁：5组爆款标题 + 精确时间轴简介 + 16:9/4:3双画幅封面"]
```

---

## 2. 致命两大坑位与核心防御铁律 (The Two Fatal Bugs & Solutions)

在中长视频制作中，曾经暴露出两个直接导致“音画字幕严重脱节”的致命代码级漏洞，后续所有工程必须严格遵守以下防御算法：

### 2.1 铁律一：画面切镜必须与台词语义毫秒级绑定 (Semantic Shot Script Binding)
* ❌ **惨痛教训（机械均分导致画面脱节）**：
  在代码中切勿写出 `base_dur = total_dur / num_shots`（例如将 21 个分镜死板均分为每镜 33.1 秒）。这会导致画面切换完全脱离说话人的实际进度——可能台词在第 11 秒就已讲完该话题，画面却硬拖到 33 秒才切换；讲到宏观数据对比时，图表画面严重滞后几分钟。
* ✔ **黄金解决方案（台词文本与分镜一对一锚定）**：
  1. 将解说词按论点清晰切分为 $N$ 个分镜台词段（`SHOT_SCRIPTS[i]`）；
  2. 每一镜的起始时间 $T_{\text{start}}$ 必须精确锁死为其包含的**第一个词的发音起始时刻**（`words[start_idx].start`）；
  3. 每一镜的结束时间 $T_{\text{end}}$ 必须精确锁死为**下一个分镜首个词的发音时刻**；
  4. 每一分镜单独渲染生成对应时长的独立剪辑，再行合并。口播讲完该论点的一瞬间，画面自动切入下一张卡片或证据！

```python
# 规范代码实现：分镜时长与台词首尾毫秒级锁死
shot_timings = []
for i in range(len(shots_data)):
    s_words = shots_data[i]["words"]
    st = 0.0 if i == 0 else s_words[0]["start"]
    et = total_duration if i == len(shots_data) - 1 else shots_data[i+1]["words"][0]["start"]
    shot_timings.append({
        "shot_idx": i,
        "start": st,
        "end": et,
        "duration": et - st,
        "asset": SHOT_ASSETS[i]["asset"]
    })
```

---

### 2.2 铁律二：字幕切分必须按原生 WordBoundary 整词聚类 (WordBoundary Token Clustering)
* ❌ **惨痛教训（字符串粗暴截断打断词级时钟，或将英文词腰斩切两半）**：
  1. 如果在文本切分阶段按字符长度（如每满 12 字符截断）切分句子，极易将多音节词从中间腰斩（例如把“穆斯林女性”切为“穆斯林女”和“性告诉你”）。由于词级时钟将完整词语作为不可分割的原子单元返回，字符串匹配器在第 1 句提前吞噬了“女性”，导致第 2 句缺失首词。**这种错位会从第 1 句如同滚雪球一般累积漂移至结尾**，导致中后段字幕比声音滞后或超前数秒！
  2. **中英混排切词重大灾难**：如果使用简单的取半算法（`half = len(p) // 2`）或固定字数粗暴切断，极易把完整英文单词切成两半（如将 `AI` 拆成 `'A'` 在上一行、`'I'` 在下一行；把 `DirectX` 拆成 `'Dir'` 和 `'ectX'`；把 `GeForce` 拆成 `'Ge'` 和 `'Force'`）。
* ✔ **黄金解决方案（长视频宽屏整词聚类法）**：
  1. 必须先通过 **Fish Audio** 分句合成管线（`build_voice.py`）经 `ffprobe` 实测各句时长并生成包含原子词时间戳的 `words_cache.json`（`words`，每个原子 token 含 `start` 与 `end`）；
  2. 将原文标点符号（`，、。！？；：`）回填映射至对应的原子词属性中；
  3. **长视频专属字幕长度标准**：长视频（16:9 1080P/4K）与短视频规则完全不同。长视频单行推荐 **12 ~ 18 个汉字当量**（**绝对硬性物理上限不得超过 20 汉字当量**，严禁把三四十个字的复合长句整句塞入单行；超过 16~18 字遇到逗号、冒号、破折号必须强制断句拆为下一行；任何单行超过 20 汉字当量在 52pt 字号下将直接撑爆屏幕左右两侧），停留时间 **1.8 ~ 3.8 秒**（复合从句上限 **4.5 秒**）；
  4. **视觉当量测算 (Visual Length)**：英文字母、数字按 0.5 汉字宽度折算，连续英文字母作为单一原子 Token，绝对不可切断；
  5. 仅在原子词之间累加组装成字幕短句：
     - 若当前句子视觉长度已达 10~12 汉字当量且遇到自然停顿标点，或者再加入下一个词将超过 18~20 汉字当量，则立即封顶生成一条独立字幕；
  6. 每条字幕的显示起止时间直接取 `first_word.start` 与 `last_word.end`。
  7. 字符一致性断言（No Drift）：确保最终全部字幕拼接后的字符流与原始文案 100% 完全相同！

```python
# 规范代码实现：长视频原生词级聚类算法（防断英文词 + 16:9宽屏长句呼吸）
def get_word_visual_len(word_clean: str) -> float:
    cjk = len(re.findall(r'[\u4e00-\u9fff]', word_clean))
    non_cjk = len(re.sub(r'[\u4e00-\u9fff]', '', word_clean))
    return cjk + (non_cjk * 0.5)

sub_events = []
cur_group = []
cur_vlen = 0.0

for aw in s_words:  # 遍历不可分割的原子词 (Token)
    w_vlen = get_word_visual_len(aw["clean"])
    # 若再加一个词会超过长视频上限 (18~20字当量)，且当前已有词，则断句闭合
    if cur_group and (cur_vlen + w_vlen > 18.0):
        c_text = "".join([w["text"] + w["trailing_punct"] for w in cur_group]).strip()
        sub_events.append({"text": c_text, "start": cur_group[0]["start"], "end": cur_group[-1]["end"]})
        cur_group = []
        cur_vlen = 0.0
        
    cur_group.append(aw)
    cur_vlen += w_vlen
    has_stop = any(p in aw["trailing_punct"] for p in "，、。！？；：")
    # 长视频规则：若遇到逗号句号且长度适中 (>=11字当量)，断句闭合
    if has_stop and cur_vlen >= 11.0:
        c_text = "".join([w["text"] + w["trailing_punct"] for w in cur_group]).strip()
        sub_events.append({"text": c_text, "start": cur_group[0]["start"], "end": cur_group[-1]["end"]})
        cur_group = []
        cur_vlen = 0.0

if cur_group:
    c_text = "".join([w["text"] + w["trailing_punct"] for w in cur_group]).strip()
    sub_events.append({"text": c_text, "start": cur_group[0]["start"], "end": cur_group[-1]["end"]})
```

---

## 3. 视觉画面设计与现代极简浅色排版铁律 (Visual Asset Factory - Light Theme Standard)

中长视频切忌单张图片停留超过 40 秒，更严禁做成大段文字堆砌的“幻灯片/文字阅读板”。全面采用**现代极简浅色主题 (Light Studio & Paper Aesthetic)** 与 **真实素材/纯白微透浮层** 规范，对齐 Apple / Stripe / Vox 高端纪录片质感：

### 3.0 图像第一性原则与真实素材优先 (Visual-First Principle)
1. **能用图片绝不用文字 (Pictures Over Text Always)**：
   - 凡台词解说中出现的**生活实物、日化消费品、食品餐饮、家庭场景、具体事件（例如烧麦、洗发水、抽纸、塞爆的冰箱冷冻室、超市大促货架、手机直播界面等）**，**绝对严禁使用代码画几个纯色方框并在框里写文字（如画6个红框写“烧麦”）替代真实视觉**！
   - 必须通过网络下载（Wikimedia Commons、Unsplash、Pexels、官方实物图或搜索引擎高清实拍）或生成高质感实物照片，并施加电影感平缓运镜（Ken Burns Slow Zoom/Pan）；
2. **文字仅作画龙点睛的微弱指示**：中景 85% 以上空间留给真实视觉主体，纯文字说明仅限顶部单行大标题或中下部单行浅色胶囊条，严禁让观众“阅读大面积文字幻灯片”。

### 3.1 浅色核心设计铁律（兼有不走极端 · 严禁遮挡画面）
> **协同原则**：历史/社会调查类视频优先 100% 真实历史照片与文献原件（对齐 `workflows/03`），本节的极简悬浮胶囊仅作轻量画龙点睛，严禁满屏手绘假 PPT 列表。
1. **纯净通透底色优先 (Porcelain Light Canvas First)**：
   - 底层画布基准采用高雅瓷白 / 浅灰白（`BG_BASE=(248, 250, 252)` / `#F8FAFC`）或高质感自然光实景打底，搭配极淡的 Slate 细网格（`GRID_COLOR=(226, 232, 240, 140)`）与环境柔焦光晕，彻底取缔压抑深暗的 PPT 简报底板；
2. **极简浮层，释放 85%+ 画面空间 (Minimalist Light HUD Floating Capsule)**：
   - 严禁在画面中景大面积堆砌暗色实底大方块与多行字列表！中画幅 85% 以上必须完全透光留白；
   - 核心图表/终端若需容器，一律采用纯白微透磨砂浮层（`CARD_BG=(255, 255, 255, 245)` + 细边框 `(226, 232, 240, 240)` + 柔和立体弥散微投影），文字统一使用高对比度曜石沉稳黑（`TEXT_MAIN=(15, 23, 42)`）与辅助灰（`TEXT_MUTED=(100, 116, 139)`）；
3. **单行浅色悬浮胶囊 (Single Floating Light Pill)**：
   - 文字结构极度克制精炼，仅在画面中下部（Y: 790 ~ 842）悬浮 1 个极窄单行胶囊条（高度 52px，纯白微透磨砂底 `(255, 255, 255, 240)` + 极细浅灰边框 `(203, 213, 225, 220)` + 轻柔弥散投影），承载 1 个核心对比关键词或 3 步极简箭头流程；
4. **三段式几何排版红线（紧凑呼吸感 · 杜绝大面积空旷断层）**：
   - **顶部安全区 (Y ≤ 150)**：浅色保护渐变（`RGBA(248, 250, 252, alpha)`） + 类别胶囊 Tag + 曜石黑单行大标题（36pt，加浅灰软投影）；
   - **中部与中下部视觉区 (Y: 150 ~ 845)**：高质感浅色摄影/真实物证主体，中下部（Y: 790~842）悬浮纯白微透极窄胶囊条；
   - **底部字幕区 (Y: 948 ~ 998)**：ASS 字幕 MarginV=75~80，底部浅色渐变从 Y: 820 起始平滑过渡至 `(248, 250, 252, 240)`，确保画面视觉胶囊与底部字幕之间仅保留 70~85px 舒适紧凑空白，杜绝空旷脱节。

---

## 4. 运镜与视听混流标准 (FFmpeg Audio & Video Engineering)

### 4.1 六维全动态电影运镜 (Ken Burns Continuous Dynamics · 4x 超采样防抖版)
静态画面必须赋予持续流动的电影生命力。**防抖红线**：FFmpeg `zoompan` 的裁剪起点 `(x, y)` 按整数像素截断，直接对 `1920:1080` 做慢速推拉会产生明显 1px 阶跃微抖；因此所有 `zoompan` 运镜**必须在进入前先 4 倍 Lanczos 超采样至 `7680×4320`**（等效 0.25px 亚像素精度），再由 `zoompan` 输出 `s=1920x1080` 下采样抗锯齿。根据每个分镜的实际帧数 $d$ 持续平滑计算（杜绝提前静止），循环交替运用以下 6 种动力学函数：
1. **持续推镜头 (Slow Zoom In)**：`scale=7680:4320:flags=lanczos:force_original_aspect_ratio=increase,crop=7680:4320,zoompan=z='1.0+0.12*(on/{d})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={d}:s=1920x1080:fps=30`（$1.0 \to 1.12$ 持续推近聚焦核心主体）
2. **持续拉镜头 (Slow Zoom Out)**：`scale=7680:4320:flags=lanczos:force_original_aspect_ratio=increase,crop=7680:4320,zoompan=z='1.12-0.12*(on/{d})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={d}:s=1920x1080:fps=30`（$1.12 \to 1.0$ 持续拉远纵览全局）
3. **向右巡视移镜 (Pan Right)**：`scale=7680:4320:flags=lanczos:force_original_aspect_ratio=increase,crop=7680:4320,zoompan=z='1.10':x='(iw-iw/zoom)*(on/{d})':y='ih/2-(ih/zoom/2)':d={d}:s=1920x1080:fps=30`（1.10 景深下平缓向右扫描）
4. **向左巡视移镜 (Pan Left)**：`scale=7680:4320:flags=lanczos:force_original_aspect_ratio=increase,crop=7680:4320,zoompan=z='1.10':x='(iw-iw/zoom)*(1-on/{d})':y='ih/2-(ih/zoom/2)':d={d}:s=1920x1080:fps=30`（1.10 景深下平缓向左反向扫描）
5. **向下俯瞰摇镜 (Tilt Down)**：`scale=7680:4320:flags=lanczos:force_original_aspect_ratio=increase,crop=7680:4320,zoompan=z='1.10':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(on/{d})':d={d}:s=1920x1080:fps=30`（垂直纵深向下俯视运镜）
6. **向上仰视摇镜 (Tilt Up)**：`scale=7680:4320:flags=lanczos:force_original_aspect_ratio=increase,crop=7680:4320,zoompan=z='1.10':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{d})':d={d}:s=1920x1080:fps=30`（垂直纵深向上仰视运镜）

### 4.2 音频混流标准 (Pure Voiceover or Optional Theme BGM)
* **灵活支持纯净人声与主题配乐**：不强制取消 BGM。若项目未提供 `bgm.mp3`，则采用纯净人声（`volume=1.0`）直推；若在 `assets/bgm.mp3` 或项目根目录提供配乐，则自动将 BGM 压低至 `volume=0.10~0.15` 后与人声混流，避免干扰解说词清晰度；
* **人声音量与淡入淡出**：使用 Fish Audio 标准化人声音轨（`voice.mp3`，-16 LUFS），音量保持 `volume=1.0`；成片尾部自然预留 1.5 秒微弱静音；
* **单轨直推混流指令（无 BGM 时）**：
```bash
ffmpeg -y -i raw_video.mp4 -i voice.mp3 \
  -filter_complex "[0:v]ass=subtitles.ass[vout]" \
  -map "[vout]" -map 1:a \
  -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest \
  最终成片_1080P.mp4
```

### 4.3 ASS 矢量高穿透字幕样式规范
```ini
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK SC,52,&H0000FFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0.5,0,1,3.6,1.5,2,40,40,75,1
```
* **字号**：`52 ~ 54` 磅大字（清晰易读）；
* **颜色**：`&H0000FFFF`（明亮正黄，高辨识度与穿透力）；
* **描边**：`3.6px` 纯黑粗描边 + `1.5px` 柔和阴影，确保在任何白底或杂色底上均不吞字；
* **底部边距**：`MarginV=75`（或 80），既避开播放器控制栏与悬停进度条，又与上方胶囊保持 **70 ~ 85px** 紧凑舒适呼吸间距。

---

## 5. 宣发物料全案自动生成门禁 (Automated Publishing Deliverables Gate)

视频压制完成后，工程根目录下必须自动生成独立的 `发布文案.md` 与多画幅封面，禁止等待用户二次开口索要：

1. **`发布文案.md` 必备清单**：
   - 5 组爆款备选标题（按反差悬念型、事实核查型、认知思辨型独立 ```text 代码块包裹）；
   - B站完整视频简介（包含引言、**根据配音实际时间戳自动生成的精确章节时间轴**、弹幕投票与置顶讨论引导）；
   - 微信公众号/动态专栏 120 字精炼摘要；
   - 平台算法标签组（通用 Tags 与 B站专属 Tags）；
   - 字字对应的纯净口播解说词全文。
2. **B站双画幅封面交付（统一对接 `bilibili-editorial-cover`，坚决不做 3:4）**：
   - 统一调用 **[`bilibili-editorial-cover`](../bilibili-editorial-cover/SKILL.md)**（`scripts/render_bili_cover.py`）生成暖白纸媒杂志风双封面：
   - **16:9 横屏官方主封面** (`1920 × 1080`)：右下角播放时长角标安全区纯净无遮挡；
   - **4:3 移动端卡片封面** (`1440 × 1080`)：双画幅安全构图；
   - **终版封面归档提醒**：定稿发布（或线上换图）后，提醒创作者保存/重命名为 **`终版封面_16比9_横屏主封面.jpg`** 与 **`终版封面_4比3_移动端卡片.jpg`**。

---

## 6. 完工验收门禁清单 (Definition of Done - DoD)

向用户交付任何 Video Essay 深度调查视频作品时，工程目录必须同时具备：
- [x] `[项目名]_深度调查_1080P.mp4` (视频最终成片)
- [x] `voice.mp3` + `subtitles.ass` (音画源文件，287+ 行词级时钟严格对齐)
- [x] `timeline.json` (包含 21 个分镜与全部字幕的毫秒级元数据)
- [x] `assets/` 目录（包含全部真实图档与 1080P 沙盘卡片，及可选 `bgm.mp3`）
- [x] `封面_16比9_横屏主封面.jpg` + `封面_4比3_移动端卡片.jpg`
- [x] `发布文案.md` (全套发布文案代码块包裹) + `口播词.md`
- [x] **移动端交互直显原则**：在回复消息正文中，直接展示精选标题、视频简介与时间轴，让用户在移动端无需打开文件即可一键复制发布！
