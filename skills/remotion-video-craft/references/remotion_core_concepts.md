# Remotion 核心概念与运行时原语 (Remotion Core Concepts)

Remotion 是将 **React 作为视频画布、把当前帧编号 (Frame) 作为状态** 的前端视频渲染框架。掌握 Remotion 的核心在于理解“时间到像素”的确定性映射。

---

## 1. 核心架构与设计哲学 (Architecture)

```mermaid
flowchart LR
    Root["Root.tsx<br/>(注册 Composition)"] --> Comp["Composition<br/>(尺寸/帧率/总帧数)"]
    Comp --> Main["MainVideo.tsx<br/>(时间轴调度)"]
    Main --> Hook["useCurrentFrame()<br/>(当前渲染帧 0..N)"]
    Hook --> Interp["interpolate() / spring()<br/>(插值状态驱动样式)"]
    Interp --> Render["Chromium Headless<br/>(截取每帧图片并喂给 FFmpeg)"]
```

- **确定性渲染 (Deterministic Rendering)**：给定相同 `frame`，组件输出的 DOM/CSS/Canvas 必须 100% 相同。绝对禁止在组件内使用 `Date.now()`, `Math.random()`（不带固定 seed）或未受控的异步操作。
- **虚拟时钟 (Virtual Clock)**：渲染过程不依赖真实物理时间流逝，即使单帧需要 500ms 渲染，输出的视频依然是丝滑的 30fps/60fps。

---

## 2. 关键 Hooks 与工具函数

### ① `useCurrentFrame()`
返回当前渲染的绝对帧编号（整数，从 0 开始递增）。
```tsx
import { useCurrentFrame } from 'remotion';

const frame = useCurrentFrame();
// 将帧转为绝对秒数
const currentTimeInSeconds = frame / 30;
```

### ② `useVideoConfig()`
返回当前 Composition 的上下文参数：
```tsx
const { width, height, fps, durationInFrames } = useVideoConfig();
// width: 1080 (竖屏) 或 1920 (横屏)
// height: 1920 (竖屏) 或 1080 (横屏)
// fps: 30 或 60
```

### ③ `interpolate(input, inputRange, outputRange, options)`
Remotion 最强大的数学映射工具，用于将离散帧映射到 CSS 样式（透明度、位移、缩放、旋转）：
```tsx
import { interpolate } from 'remotion';

// 在 0~15 帧内，将透明度从 0 映射到 1；超过 15 帧保持 1 (clamp)
const opacity = interpolate(frame, [0, 15], [0, 1], {
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
});

// 在 10~30 帧内平滑放大 (1.0 -> 1.08)
const scale = interpolate(frame, [10, 30], [1.0, 1.08], {
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
});
```

### ④ `spring({ frame, fps, config })`
物理弹簧动画，比线性或缓动更加高级灵动，适用于徽章弹入、字幕跳跃、印章下砸：
```tsx
import { spring } from 'remotion';

const spr = spring({
  frame,
  fps,
  config: {
    damping: 12,    // 阻尼：越小弹性越强、抖动越久；越大越平稳
    stiffness: 180,  // 刚度：越大弹跳越快越硬
    mass: 0.8,      // 质量：越大惯性越重
  },
});
// spr 输出范围通常为 0 -> 1.0 (带回弹)
```

### ⑤ `interpolateColors(input, inputRange, outputRange)`
平滑过渡色值（十六进制或 RGBA）：
```tsx
import { interpolateColors } from 'remotion';

const color = interpolateColors(frame, [0, 30], ['#FF0000', '#FFDE59']);
```

---

## 3. 时序编排原语 (Sequencing)

### ① `<Sequence>`
Remotion 中的基础时间切片。将子组件置于特定的时间段内渲染，并在内部将 `useCurrentFrame()` 的坐标系归零。
```tsx
<Sequence from={0} durationInFrames={60}>
  {/* 在这里 useCurrentFrame() 得到的将是 0 ~ 59 */}
  <IntroScene />
</Sequence>

<Sequence from={60} durationInFrames={120}>
  <MainScene />
</Sequence>
```

### ② `<Series>`
用于顺延排列多个片段，无需手动计算每个片段的累计起始帧：
```tsx
import { Series } from 'remotion';

<Series>
  <Series.Sequence durationInFrames={90}>
    <Shot1 />
  </Series.Sequence>
  <Series.Sequence durationInFrames={120}>
    <Shot2 />
  </Series.Sequence>
</Series>
```

### ③ `<AbsoluteFill>`
Remotion 专用的绝对定位满屏容器，相当于：
`position: absolute; top: 0; left: 0; right: 0; bottom: 0; width: 100%; height: 100%;`
用于多层画面合成（背景层、前景层、字幕层、滤镜层）。

---

## 4. 媒体与静态资源加载 (Media & Assets)

### ① `staticFile(path)`
Remotion 中引用 `public/` 目录下静态资源的唯一标准方式：
```tsx
import { Img, Audio, staticFile } from 'remotion';

// 引用 public/images/cover.jpg
<Img src={staticFile('images/cover.jpg')} />

// 引用 public/audio/voiceover.mp3
<Audio src={staticFile('audio/voiceover.mp3')} volume={1.0} />
```

### ② `<Audio>` 与音画卡点
- 支持 `startFrom`（音频起始偏移）、`endAt`（音频截断）。
- 音频音量插值（淡入淡出 / BGM 避让 Ducking）：
```tsx
const bgmVolume = interpolate(frame, [0, 30, 200, 230], [0, 0.25, 0.25, 0], {
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
});
<Audio src={staticFile('audio/bgm.mp3')} volume={bgmVolume} loop />
```

### ③ `<Img>` vs 传统 `<img>`
Remotion 提供的 `<Img>` 会自动挂钩 `useDelayRender()`，在图片完全解码前暂停渲染引擎，杜绝因为网速或磁盘 I/O 导致的帧闪烁或白屏。
