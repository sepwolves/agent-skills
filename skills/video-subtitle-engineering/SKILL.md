---
name: video-subtitle-engineering
description: >-
  Dedicated engineering skill for video subtitle design, clause-level breath splitting,
  high-visibility yellow ASS styling, and TTS pronunciation calibration across 16:9 and 9:16 video formats.
---

# 视频字幕与意群切分工程规范 (Video Subtitle Engineering)

本技能专注于解决短视频与中长视频制作中**“字幕拥挤难读、字号位置遮挡、长难句缺少呼吸感、多音字读错”**四大核心视听工程痛点。无论底层使用何种制作或渲染工具（FFmpeg、剪映、CapCut、Manim、Remotion、PR），均严格执行本规范。

---

## 1. 意群切分与防拥挤铁律 (Clause-Level Breath Splitting)

### 1.1 拥挤痛点与完播率折损
若将整句长句（>20字）直接作为单条字幕输入，会导致屏幕底部出现长达 40~50 字的横向长行，停留时间长达 6~9 秒。观众大脑容易产生视觉与阅读疲劳，直接导致完播率与留存率大幅下滑。

### 1.2 黄金拆分标准：短视频 vs 长视频双轨制 (Dual-Mode Splitting Standards)

在视听工程中，**短视频与长视频是两种完全不同的字幕规则**，必须根据作品形态分别执行：

| 维度 | 短视频模式 (Short-Form: 9:16 / 1分钟快节奏) | 长视频模式 (Long-Form: 16:9 宽屏 / B站 / YouTube / Video Essay) |
| :--- | :--- | :--- |
| **画面基准** | `1080 × 1920` (竖屏) | `1920 × 1080` (横屏) |
| **单行字数建议** | **8 ~ 12 个汉字**（随口播高频跳动） | **12 ~ 18 个汉字**（保护逻辑主谓宾完整性） |
| **单行绝对上限** | **≤ 14 汉字**（绝对死线 14 字） | **≤ 20 汉字**（硬性物理死线 20 字当量，杜绝溢出屏幕） |
| **单条停留时间** | **1.2 ~ 2.5 秒**（上限 3.0 秒） | **1.8 ~ 3.8 秒**（复合从句允许上限 4.5 秒） |
| **阅读视线体验** | 手机竖屏单点聚焦，快闪促完播 | 宽屏横向舒展，避免过于破碎引发眼球频繁闪烁疲劳 |
| **自然断句粒度** | 短语短意群、口播微停顿点切断 | 完整分句、转折/因果从句、独立论点单元切断 |

* **标点符号清洗**：进入最终字幕渲染前，剔除行尾多余句号、逗号、顿号、分号，仅保留文本主体（疑问句保留问号），保持画面通透与美观。

```text
【长视频范例（宽屏沉浸，语义连贯，不碎切）】：
我们在网上经常听到这种说法，什么对什么降了100倍。  (18.5字当量 · 停留2.8s)
可如果降了一倍，这个数字就直接清零了！               (16.0字当量 · 停留2.3s)

【短视频范例（竖屏聚焦，高频跳动）】：
我们在网上经常听到这种说法：   (12字 · 停留1.8s)
什么对什么降了100倍。          (10字 · 停留1.5s)
可如果降了一倍，               (7字  · 停留1.1s)
这个数字就直接清零了！         (10字 · 停留1.6s)
```

### 1.3 核心教训：文本不一致导致的时间轴累积漂移 (Drift Prevention SOP)
* **惨痛教训**：切分字幕时，**严禁脱离音频擅自“同义替换/人工精简”台词**（如将口播中的“大火星一下落”简写为“大火星西坠”，“在天空最高处”缩写为“最高处”）。当字幕文本与 Fish Audio 合成音频及 `words_cache.json` 词流出现差异时，基于字符距离或贪心匹配的时钟累加器会产生不可逆的累积时间漂移，导致视频从第 3 幕起字幕与声音严重脱节、时间戳前移或后滞数秒。
* **铁律与解法**：
  1. 字幕意群列表**必须 100% 取自输入 TTS 的原始解说词（`raw_text`）**，仅通过标点符号（逗号、句号、感叹号、分号）和逻辑意群做切分；
  2. 严禁只改字幕不改配音，或只改配音不改字幕；若需修改台词字句，必须同步重新运行 TTS 生成全新配音与词级时钟文件。

### 1.4 英文单词与原子 Token 绝对防拆红线 (English Word & Token Integrity Rule)
* ❌ **致命低级 Bug**：在分句折行时使用盲目取半算法（如 `half = len(p) // 2`）或按固定字数截断，直接将一个完整的英文单词腰斩成两半！
  - 典型事故：把 `AI` 拆成 `'A'` 在前一段、`'I'` 在后一段；把 `DirectX` 拆成 `'Dir'` 和 `'ectX'`；把 `GeForce` 拆成 `'Ge'` 和 `'Force'`；把 `Xbox` 拆成 `'X'` 和 `'box'`。
* ✔ **不可分割原子法则与算法**：
  1. **英文词原子性**：连续的英文字母、数字组合（`[A-Za-z0-9]+`，如 `AI`、`GPU`、`NVIDIA`、`Agent`、`Claude`、`Blackwell`、`RTX 4090`、`7.5倍`）为不可分割的原子 Token，绝对禁止在其内部落刀切分！
  2. **中英混排视觉当量 (Visual Length)**：在屏显中，1 个英文字母的物理宽度约相当于 0.5 个汉字。严禁将 6 字母机械当成 6 汉字！
     $$\text{VisualLength} = \text{CJK\_Chars} + 0.5 \times \text{Non\_CJK\_Chars}$$
     例如：“英伟达在中国AI芯片市场的份额” 视觉当量为 $12 + 2 \times 0.5 = 13$ 字，在长视频模式（上限 20~22 字）下**整句单行显示非常优雅，绝对不需要切开**！
  3. **安全切分点探测算法**：
     若句子超长确需拆分，必须探测候选点是否处于英文词内部；若处于英文词内部，必须向左/右跳出该词边界，确保词汇 100% 完整进入前句或后句：
     ```python
     def find_safe_split_point(text: str, target_idx: int) -> int:
         def is_inside(idx):
             return (0 < idx < len(text) and 
                     bool(re.match(r'[A-Za-z0-9_]', text[idx-1]) and re.match(r'[A-Za-z0-9_]', text[idx])))
         if not is_inside(target_idx):
             return target_idx
         left, right = target_idx, target_idx
         while left > 0 and is_inside(left): left -= 1
         while right < len(text) and is_inside(right): right += 1
         return left if (left > 0 and (target_idx - left <= right - target_idx)) else right
     ```

---

## 2. 高穿透力字幕视觉参数标准 (High-Visibility Subtitle Styling)

采用 ASS 矢量字幕格式定义样式。在明暗复杂画面（高亮白色背景、深暗背景、极度杂乱背景）中，必须保证 **100% 穿透力与防吞字**。

| 画面画幅 | 画布基准 (`PlayRes`) | 字号 (`Fontsize`) | 字色 (`PrimaryColour`) | 描边与阴影 (`Outline`) | 底部边距 (`MarginV`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **16:9 横屏** | `1920 × 1080` | `54` (大字醒目高穿透) | `&H0000FFFF` (明亮正黄) | `3.8px` 纯黑粗描边 + `1.5px` 投影 | `75~80px` (紧凑舒适呼吸区，与上方画面保持 70~85px 间隙，杜绝空旷) |
| **9:16 竖屏** | `1080 × 1920` | `56` | `&H0000FFFF` (明亮正黄) | `3.8px` 纯黑粗描边 + `2.0px` 投影 | `430px` (彻底越过底部合集条、双行标题、进度条与操作栏) |

* **字体铁律**：统一使用思源黑体粗体（`Noto Sans CJK SC Bold`），严禁使用带细衬线宋体或超细黑体（抗锯齿压缩后易糊字）。

---

## 3. 发音与多音字校准 SOP (Pronunciation Calibration)

在机器 TTS 合成前，必须通过**同音字替换**消除多音字误读，字幕中再还原为规范正字：
* **“了之”**（如一删了之、一走了之）：TTS 易误读为轻声 `le`，正音为第三声 `liǎo`，输入 TTS 时代换为 `一删蓼之`，字幕还原为 `一删了之`；
* **“少子”**（小儿子）：易误读为 `shǎo`，正音为 `shào`，输入 TTS 代换为 `邵子`；
* **书名号与代码符号**：TTS 前清除 `《》`、`**`、`#` 等标记符号，防止读出符号名称或产生非预期卡顿。

---

## 4. VTT / SRT 转广播级 ASS 自动化工具代码

```python
import re

def convert_vtt_to_ass_16x9(vtt_path: str, ass_path: str):
    with open(vtt_path, 'r', encoding='utf-8') as f:
        content = f.read()

    ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans CJK SC,52,&H0000FFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0.5,0,1,3.5,1.5,2,40,40,75,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # 转换 00:00:00.100 -> 0:00:00.10
    def to_ass_time(t):
        t = t.strip().replace(',', '.')
        parts = t.split(':')
        return f"{int(parts[0])}:{int(parts[1]):02d}:{float(parts[2]):05.2f}"

    pattern = re.compile(r'(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{3})\r?\n([^\r\n]+)')
    matches = pattern.findall(content)

    events = []
    for start, end, text in matches:
        events.append(f"Dialogue: 0,{to_ass_time(start)},{to_ass_time(end)},Default,,0,0,0,,{text.strip()}")

    with open(ass_path, 'w', encoding='utf-8') as f:
        f.write(ass_header + "\n".join(events) + "\n")
```

---

## 5. FFmpeg 字幕硬压制命令模板

```bash
# 16:9 横屏压制
ffmpeg -y -i input_video.mp4 -i voice.mp3 \
  -vf "ass=subtitles.ass" \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest \
  output_1080p.mp4
```

---

## 6. 自动化质检门禁与视觉防重叠规范 (Automated Linter & Anti-Collision)

### 6.1 压制前自动化质检脚本 (Pre-Flight Linter)
在执行 FFmpeg 压制前，必须调用断言校验函数，阻止任何超长行、滞留行、文本不对齐或拆碎英文单词的严重缺陷：
```python
def verify_subtitles_safety(ass_path: str, raw_text: str = None, mode: str = "long"):
    """
    全自动字幕质量门禁质检
    mode: "long" (16:9 横屏深度长视频) 或 "short" (9:16 竖屏快节奏短视频)
    """
    max_len = 20 if mode == "long" else 14
    max_dur = 4.2 if mode == "long" else 3.0

    with open(ass_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    def get_visual_len(t):
        c = re.sub(r'[\s，。！？；：、“”《》（）\(\)]', '', t)
        cjk = len(re.findall(r'[\u4e00-\u9fff]', c))
        non_cjk = len(re.sub(r'[\u4e00-\u9fff]', '', c))
        return cjk + (non_cjk * 0.5)

    def parse_time(ts):
        h, m, s = ts.split(':')
        return int(h)*3600 + int(m)*60 + float(s)

    collected_text = ""
    dialogues = []
    for line in lines:
        if line.startswith("Dialogue:"):
            parts = line.strip().split(",", 9)
            if len(parts) == 10:
                start_str, end_str, text = parts[1], parts[2], parts[9].strip()
                v_len = get_visual_len(text)
                dur = parse_time(end_str) - parse_time(start_str)

                # 门禁 1：单行视觉当量上限拦截
                assert v_len <= max_len, f"❌ [{mode}模式] 字幕横向溢出: '{text}' (视觉字数 {v_len:.1f} > {max_len})"

                # 门禁 2：停留时长上限拦截
                assert dur <= max_dur, f"❌ [{mode}模式] 字幕停留过长: '{text}' ({dur:.2f}s > {max_dur}s)"

                dialogues.append(text)
                collected_text += re.sub(r'[\s，。！？、“”《》（）\(\)]', '', text)

    # 门禁 3：英文单词完整性防拆校验 (English Token Integrity Gate)
    for i in range(len(dialogues) - 1):
        t1, t2 = dialogues[i], dialogues[i+1]
        if re.search(r'[A-Za-z0-9]$', t1) and re.search(r'^[A-Za-z0-9]', t2):
            raise AssertionError(f"❌ 英文单词被腰斩拦截: '{t1}' <---> '{t2}'！严禁将完整英文单词拆成两半！")

    # 门禁 4：若传入 raw_text，断言字幕拼接文本与口播文案字符 100% 对应（防止时间轴累积漂移）
    if raw_text:
        clean_raw = re.sub(r'[\s，。！？、“”《》（）\(\)]', '', raw_text)
        assert collected_text == clean_raw, "❌ 字幕与口播文本不一致拦截！请检查是否存在人工篡改/不同义替换词！"
    
    print(f"✔ 门禁断言全部通过: 共 {len(dialogues)} 句字幕全部符合 [{mode}] 模式规范且无英文断词！")
```

### 6.2 盒模型呼吸间隙标准 (Card Spacing Rule)
- 任何垂直排列的矩形卡片、横幅或图表之间，必须显式保持 `buff >= 0.35`（约 45~60 像素）的间隔，严禁使用导致上边缘与下边缘穿模的坐标；
- 底部字幕专属区（`Y <= -2.4`，底部 200px）内，严禁放置任何内容卡片。

