# Remotion 工业级交付与全流程质检清单 (Production Checklist)

在任何 Remotion 工程开发、分镜修改与渲染交付全流程中，必须严格执行本清单的三阶段质量审查。

---

## 阶段一：前期勘测与规划 (Pre-implementation)

- [ ] **项目现状勘测 (Inspect Before Changing)**：
  - 检查当前目录是否已有 `package.json`、`remotion.config.ts` 或现有 Composition；
  - 查验已安装的 `remotion`、`@remotion/*`、`react` 版本，遵循当前版本的官方 API 规范，杜绝凭记忆盲目引入已废弃 API；
  - 严禁未经授权直接覆盖用户现有工程结构或覆盖既有分镜。
- [ ] **确定核心交付规格**：
  - 确认目标画幅：9:16（1080×1920 竖屏）或 16:9（1920×1080 横屏）；
  - 确认帧率：30 FPS（默认）或 60 FPS；
  - 确认总时长：口播配音真实物理时长（以 `ffprobe` 测得为唯一基准）。
- [ ] **媒体资产盘点 (Asset Inventory)**：
  - 配音音频：已放入 `public/audio/`，并转换为 44.1kHz / 48kHz 立体声 MP3/WAV；
  - 画面素材：已放入 `public/images/`，素材经核验无伪历史、无错误图说；
  - 字体文件：准备好跨平台字体回退或本地 `.woff2` 资产。
- [ ] **分镜编排规划 (Scene Plan)**：
  - 填写并确认 [scene_plan.md](../templates/scene_plan.md)，明确分镜 6 幕起伏与帧区间。

---

## 阶段二：代码实现与渲染约束 (Implementation Guardrails)

- [ ] **确定性渲染原则 (Deterministic Rendering)**：
  - 画面状态必须 100% 由 `useCurrentFrame()` 与 Props 驱动；
  - 严禁在渲染周期内使用 `Date.now()`, `Math.random()`（未带 Seed）或未封装的客户端原生异步调用；
  - 动画驱动必须使用 `interpolate()`（显式指定 clamp）或 `spring()`，严禁依赖不可控的 CSS `@keyframes`。
- [ ] **数据与视图分离 (Separation of Data & Views)**：
  - 字幕数据 (`SUBTITLES`) 与分镜时间轴 (`SHOTS`) 独立存放于 `data.ts`，严禁将长文案硬编码在 JSX 节点中。
- [ ] **口播与字幕 100% 字字对应 (Verbatim Lock)**：
  - 口播原稿是唯一真理源，运行 `assert_verbatim()` 校验，错一字即熔断。
- [ ] **单行防溢出与移动端安全区 (Safe Zone Enforcement)**：
  - 同一时刻仅显示一行单行字幕（≤ 13 字）；
  - 竖屏 `MarginV = 430`（底留白 430px，彻底越过抖音合集条、双行文案描述与唱片胶片）；
  - 横屏 `MarginV = 95`；
  - 核心字号 52pt~72pt，搭配耀金高亮与纯黑实心描边。
- [ ] **全向呼吸运镜 (Zero-Static Protocol)**：
  - 静态素材连续展示严禁超过 1.5 秒无运动，必须配置余弦缓动 (Cosine Easing) 运镜。

---

## 阶段三：渲染验证与最终交付 (Verification & Delivery)

- [ ] **TypeScript 类型检查**：
  - 运行 `npx tsc --noEmit`，确保无类型报错、无未定义变量、无 `NaN` 或 `Infinity`。
- [ ] **Studio 交互走查 (Preview Walkthrough)**：
  - 运行 `npx remotion preview src/index.ts`；
  - 拖动时间轴检查：
    1. 首尾帧画面是否正常（0.0 秒视听暴击，无黑屏）；
    2. 分镜转场交接处是否有闪烁或白屏；
    3. 字幕换行是否顺畅，关键词高亮是否精准对齐；
    4. 冲击力印章与报刊视差动效回弹是否自然。
- [ ] **低成本冒烟测试 (Smoke Test)**：
  - 全片较长时，先导出指定关键帧（`npx remotion still ... --frame=150`）或前 5 秒短片测试渲染链路。
- [ ] **最终 CLI 渲染与产物核验**：
  - 执行 `python render_video.py`；
  - **产物客观核验（绝对铁律）**：
    - 检查输出文件是否存在且大小 > 0MB；
    - 使用 `ffprobe` 验证分辨率、FPS、视频总时长与音频轨完整性；
    - 严禁在未经实际运行与产物验证前向用户声称“渲染成功”。
