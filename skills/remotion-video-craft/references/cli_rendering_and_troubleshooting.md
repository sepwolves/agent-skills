# Remotion CLI 命令行渲染与故障排查指南 (CLI Rendering & Troubleshooting)

本指南针对 Windows / PowerShell 环境深度优化，解决 Remotion 渲染效率、GPU 加速及 Chromium 常见故障。

---

## 1. 核心渲染命令标准语法 (Standard Render Commands)

在工程根目录下执行（已安装 `package.json` 中的依赖）：

### ① 基础标准渲染 (9:16 或 16:9 MP4)
```powershell
npx remotion render src/index.ts MainVideo out/final_video.mp4 --pixel-format=yuv420p
```
> [!IMPORTANT]
> `--pixel-format=yuv420p` 必须显式携带！如果缺失，部分老旧手机和剪映导入时会提示“无法识别的色彩格式”或黑屏。

### ② 高画质与快速并发加速渲染 (High-Performance Multi-Threading)
```powershell
npx remotion render src/index.ts MainVideo out/final_video.mp4 `
  --concurrency=4 `
  --crf=18 `
  --codec=h264 `
  --pixel-format=yuv420p `
  --gl=angle
```
- `--concurrency=4`：同时启动 4 个 Chromium 实例分块渲染帧（根据 CPU 核心数调整，推荐 4~8）；
- `--crf=18`：视觉无损压缩质量（18 极佳，23 标准）；
- `--gl=angle`：在 Windows DirectX 环境下调用 GPU 硬件加速。

### ③ 导出指定帧单张静帧预览 (Still Export)
排查某个镜头或某帧字幕时，无需全片渲染，毫秒级导出当前帧：
```powershell
npx remotion still src/index.ts MainVideo out/preview_frame_300.png --frame=300
```

---

## 2. 常见 Windows 报错排查与终极解法 (Troubleshooting)

### 故障 1：`Error: Failed to launch the browser process (Chromium)`
- **原因**：Windows 权限受限或缺少 Chromium 依赖库。
- **解法**：在 `remotion.config.ts` 中配置 Chromium 启动参数禁用沙盒：
```typescript
import { Config } from '@remotion/cli/config';

Config.setChromiumOpenGlRenderer('angle');
Config.overridePuppeteerConfig((current) => ({
  ...current,
  args: [
    ...(current.args ?? []),
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--disable-web-security',
    '--disable-features=IsolateOrigins,site-per-process',
  ],
}));
```

### 故障 2：复杂 2.5D / Canvas / 滤镜导致内存溢出或卡在 99%
- **原因**：并发线程过高（如默认采用了 16 核并发），Node.js 和 Chromium 耗尽 16GB/32GB 内存。
- **解法**：
  1. 将并发数显式降低：`--concurrency=2` 或 `--concurrency=4`；
  2. 启用单机分段内存释放：`--gl=swangle`（使用纯软件安全光栅化，虽然慢 15%，但极度稳定绝不崩溃）。

### 故障 3：视频导出的中文字体变宋体或乱码
- **原因**：Chromium Headless 环境未能识别系统特定字体。
- **解法**：
  1. CSS 中必须提供强壮的跨平台字体回退链：
     `fontFamily: '-apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "SimHei", sans-serif'`
  2. 或者使用 Remotion Google Fonts / 本地 `@font-face` 引入 `.woff2` 文件并放置在 `public/fonts/`。

### 故障 4：本地实时预览启动 (Studio Preview)
编写组件过程中，使用 Web 界面实时调试（支持拖动时间轴、缩放视图、音量调节）：
```powershell
npx remotion preview src/index.ts
```
在浏览器中打开 `http://localhost:3000`。
