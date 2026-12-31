---
name: bilibili-editorial-cover
description: >-
  Permanent Bilibili dual-aspect (16:9 1920x1080 & 4:3 1440x1080) cover design system:
  「暖白纸媒杂志风」v2.0. Combines a warm-ivory editorial frame (#F4F1EA), high-contrast
  dark-inset hero visuals, dual-track non-repeating CTR copy rules, dual-crop framing,
  and an automated Pillow CLI renderer (scripts/render_bili_cover.py) with automatic
  CJK punctuation fallback. Never generates 3:4 covers.
---

# B站专属封面规范 v2.0（暖白纸媒杂志风 · 16:9 & 4:3）

本技能为 `_待完成/_b站` 全部 B 站中长视频的永久封面规范与渲染引擎。像素尺寸、纸纹噪点、装裱投影、字体回退与安全区避让均由 [render_bili_cover.py](scripts/render_bili_cover.py) 自动执行。

---

## 一、统一视觉母版与战线分色（`--track`）

| 战线 | 适用题材 | 主强调色 | 栏目签配色 | `【...】` 高亮表现 |
| :--- | :--- | :--- | :--- | :--- |
| **`tech`** | 科技、AI、开源争议、热点拆解 | 国际新闻红 `#D62828` | 红底白字 | 新闻红大字 |
| **`think`** | 商业、财经、法理思辨、认知方法 | 琥珀金 `#B56E08` + `#F2B705` | 炭黑底亮金字 | 荧光黄纸条底衬 |
| **`history`** | 历史考据、人物志、制度与档案 | 墨曜黑 `#1C1917` + 古金 `#C49328` + 印章红 `#9B2226` | 黑底古金字 | 印章红大字 |

**严格四要素**：
1. 顶部报头栏：直角栏目签（2~6 字）+ 极简英文栏目码；
2. 双行巨字主标题：`|` 分行（每行 4~8 字），`【...】` 仅高亮 1 处核心反差词；
3. 可选 1 行短副钩：`≤ 14` 字，补充第二层信息；
4. 1 张装裱主图 + 可选倾斜印章（2~4 字，传 `--stamp ""` 隐藏）。

🚫 **禁令**：坚决不做 `3:4` 竖屏封面；严禁深蓝 PPT 网格、圆角关键词胶囊堆砌、长段小字与厚黑卡通描边。

---

## 二、高点击率四铁律（经频道 4.4★ 数据验证）

1. **外白内深 · 双层跳色**：外框保持暖白纸底 `#F4F1EA`（在暗色信息流跳出）；**装裱框内主图强制深色高对比背景**（深墨绿 `#173A2B` / 深炭蓝 `#16202A` / 深墨褐 `#1E1B18`）+ 亮象牙白主体 + **1 处高饱和绯红或明黄视觉锚点**。严禁暖白框套浅灰/白底空建筑素描。
2. **封标双轨禁复读**：封面大字只抛 **1 个 0.3 秒读懂的具象反差钩子**（反直觉算式、荒诞结果、冲突瞬间）；视频标题负责补**背景纵深与悬念**，核心短语严禁与封面复读；短副钩不得抄写标题。
3. **双画幅安全构图（一套 16:9 底图撑起两个画幅）**：`16:9` 右栏框约 `1.07:1`、`4:3` 下栏框约 `2.7:1`。生图核心主体须锁定中部安全带（`X: 12%~88%, Y: 22%~78%`），四周延展深色氛围，确保两画幅都不切头断脚。主图严格**零文字、零水印、零血腥武器**。
4. **B 站去敏与受众对齐**：硬性拦截极限词 `最`/`顶级`；避开暴力降权高危词（`爆头`/`私刑`/`虐杀`/`血腥`）；栏目签优先对齐频道核心受众（如 `历史档案`、`教育史档案`、`科技深度拆解`、`商业复盘`）。

---

## 三、主图生成骨架与水印门禁

优先使用高对比真实新闻/历史照片；AI 生成插画时直接复用以下骨架：

```text
High-contrast 16:9 editorial print illustration (The Economist / New Yorker silkscreen &
ink-engraving style). Deep [midnight-navy #16202A / dark chalkboard-green #173A2B /
charcoal-umber #1E1B18] background with crisp warm-ivory (#F4F1EA) highlights and ONE
vivid [crimson #C8232C / amber-gold #F2B705] focal accent. Strong chiaroscuro contrast
for small-thumbnail readability. Keep ALL focal subjects tightly centered inside the
safe band (X: 12%-88%, Y: 22%-78%) with dark atmospheric space extending to edges.
Subject: [1 concrete visual conflict or stark metaphor — human action, object contrast].
STRICTLY NO text, NO letters, NO numbers, NO watermarks, NO logos, NO gore, NO weapons
pointed at people.
```

AI 图片落地后执行去水印门禁（如目录含中文路径导致 OpenCV 读取告警，须补做肉眼核验右下角零四角星残影）：

```powershell
python "skills/gemini-watermark-remover/scripts/gemini_watermark_remover.py" --inplace --quiet "<项目目录>\assets"
```

---

## 四、CLI 一键出图命令

```powershell
python "scripts/render_bili_cover.py" `
  --track history `
  --image "assets\cover_hero.png" `
  --kicker "<栏目签 2~6字>" `
  --issue "<ENGLISH · TAG>" `
  --title "<第一行4~8字>|【<高亮反差词>】" `
  --subtitle "<可选短副钩 ≤14字>" `
  --stamp "<可选印章 2~4字>" `
  --duration "08:00" `
  --out-dir "." `
  --showcase "preview_showcase.jpg"
```

常用微调参数：`--crop-x` / `--crop-y`（默认 `0.5`，`0~1` 裁切锚点）、`--zoom`（默认 `1.0`）、`--stamp-angle`（默认 `-8.0`）、`--grayscale-bg`（转报刊黑白影调）。

---

## 五、出图 5 项必检验收清单

1. 用 `read_file` 逐一查看 `封面_16比9_横屏主封面.jpg`、`封面_4比3_移动端卡片.jpg` 与 `preview_showcase.jpg`；
2. 核验 `276×207` 手机双列缩略图下 **核心大字 + 内图高对比主体** 0.3 秒清晰可读；
3. 核验零缺字豆腐块（脚本已启用字库 cmap 逐字回退至 `Noto Sans SC Bold`）、零印章压脸/压关键道具；
4. 核验 `16:9` 右下角播放时长安全区纯净无遮挡，两张成图体积均 `< 2.0 MB`；
5. 核验底图右下角零 AI 水印，标题与封面互补不复读且不含极限/高危降权词；
6. **终版封面归档提醒**：作品定稿发布（或线上换图）后，务必提醒创作者将实际上传的那版封面留档/重命名为 **`终版封面_16比9_横屏主封面.jpg`** 与 **`终版封面_4比3_移动端卡片.jpg`**，方便后续导出明细表精确复盘。
