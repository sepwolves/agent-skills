# 影视级短视频分镜与时间轴规划表 (Scene & Timeline Plan)

在编写 Remotion 代码与渲染前，先明确全片 6 幕叙事弧线、帧时序与动效组件映射：

| 幕次 / 分镜 | 叙事目的 (Purpose) | 起始帧 (Start) | 时长帧 (Duration) | 对应的口播台词 (Narration) | 视觉素材 (Asset) | 运镜与动效组件 (Motion / Component) |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **ACT 1: Hook (前置暴击)** | 0.0 秒视听冲击 + 2.5 秒反常识悬念 | 0 | 75 (2.5s) | *“都以为……其实……”* | `images/shot_01.jpg` | `CinematicFrame` (zoom_in) + `ChapterPill` |
| **ACT 2: Context (背景铺垫)** | 时代困境、人物登场、暗流涌动 | 75 | 120 (4.0s) | *交代历史坐标与深层动机* | `images/shot_02.jpg` | `CinematicFrame` (dolly_in) |
| **ACT 3: Conflict (矛盾爆发)** | 利益撕裂、生死抉择、双重视角对撞 | 195 | 150 (5.0s) | *残酷代价与不可调和的矛盾* | `images/shot_03_a.jpg`<br/>`images/shot_03_b.jpg` | `SplitDuel` (冰与火对决分屏) |
| **ACT 4: Peak (中段高潮)** | 40%~60% 黄金峰值、颠覆性真相揭晓 | 345 | 90 (3.0s) | *全片最惊悚/最震撼的定论台词* | `images/shot_04.jpg` | `SlamStamp` (印章强力下砸+白闪暴击) |
| **ACT 5: Consequence (残酷代价)** | 历史结局、命运唏嘘、真实档案解密 | 435 | 150 (5.0s) | *揭开被遗忘的历史档案与代价* | `images/shot_05.jpg` | `NewspaperScandal` (复古报刊视差微距) |
| **ACT 6: Closing (颠覆反思)** | 颠覆收尾、古典章回多米诺连环悬念 | 585 | 120 (4.0s) | *“和你之前知道的完全不一样”* | `images/shot_06.jpg` | `CinematicFrame` (zoom_out) + `CardFlock` |

---

## 编排填表原则：
1. **音频是唯一时间轴骨架**：单幕时长必须由该句口播音频实际秒数换算：`durationFrames = Math.round(seconds * fps)`；
2. **消灭单调重复**：相邻分镜的运镜必须交替（推 ➔ 拉 ➔ Dolly ➔ 分屏 ➔ 下砸），避免连续 3 个分镜同一景别；
3. **情绪峰值锁定在黄金中段**：最戏剧性、最具冲击力的动效（`SlamStamp`）必须安排在全片 40%~60% 处。
