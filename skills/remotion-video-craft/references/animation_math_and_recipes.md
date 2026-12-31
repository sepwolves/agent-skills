# 动效数学公式与高质感配方库 (Animation Math & Recipes)

Remotion 的核心优势是纯数学精确控制。本手册汇集经过千万级爆款短视频检验的高级动效配方、物理弹簧参数与 2.5D 运镜数学模型。

---

## 1. 物理弹簧参数矩阵 (Spring Presets)

Remotion 的 `spring()` 接受 `damping`（阻尼）、`stiffness`（刚度）、`mass`（质量）。不同组合对应不同情绪重力：

| 动效预设名称 | 适用场景 | damping | stiffness | mass | 视觉感受 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`snappy_pop`** | 字幕登场、标签徽标弹出、ICON 点击 | 12 | 220 | 0.6 | 极快弹出，轻微弹性，无拖泥带水 |
| **`heavy_slam`** | 戏剧性定性印章、高能事实下砸、红字暴击 | 10 | 240 | 0.85 | 沉重下砸，伴随强回弹与冲击力 |
| **`gentle_float`** | 章节药丸、右上角角标、卡片悬浮 | 15 | 110 | 1.0 | 柔和丝滑，无明显抖动，高级科技/人文感 |
| **`dramatic_wobble`** | 警告震颤、打脸音效、心跳脉冲 | 8 | 180 | 0.7 | 连续多次晃动，戏剧性紧张 |

### 代码速查：
```tsx
const entranceSpring = spring({
  frame: frame - startFrame,
  fps,
  config: { damping: 12, stiffness: 220, mass: 0.6 },
});
const scale = interpolate(entranceSpring, [0, 1], [0.85, 1.0]);
const opacity = interpolate(entranceSpring, [0, 1], [0, 1]);
```

---

## 2. 2.5D 深度运镜数学模型 (Ken Burns Camera Matrix)

彻底消灭死板的机械平移。在标准短视频中，运镜必须配合**余弦缓动 (Cosine Ease-in-out)**，使画面有呼吸般的起步与刹车：

### ① 余弦平滑进度因子 (Cosine Easing Factor)
```tsx
// progress 为 0 到 1 的线性时间比率
const progress = Math.min(1, Math.max(0, (frame - startFrame) / duration));
// 余弦平滑因子：起步缓、中间匀速、结尾缓
const eased = (1 - Math.cos(progress * Math.PI)) / 2;
```

### ② 6 大核心运镜类型数学公式：
```tsx
let scale = 1.0;
let translateX = 0;
let translateY = 0;
let rotateY = 0; // 3D 轴微倾
let rotateZ = 0;

switch (motionType) {
  case 'zoom_in': // 微推 (眼神聚焦 / 核心细节)
    scale = interpolate(eased, [0, 1], [1.0, 1.08]);
    break;

  case 'zoom_out': // 微拉 (全貌展开 / 历史宿命感)
    scale = interpolate(eased, [0, 1], [1.08, 1.0]);
    break;

  case 'pan_left': // 水平左移 (长卷展开 / 视线流动)
    scale = 1.06; // 必须略微放大以防平移漏底
    translateX = interpolate(eased, [0, 1], [30, -30]);
    break;

  case 'pan_right': // 水平右移
    scale = 1.06;
    translateX = interpolate(eased, [0, 1], [-30, 30]);
    break;

  case 'dolly_in_tilt': // 电影级三维推移 + 微微侧仰 (2.5D 空间感)
    scale = interpolate(eased, [0, 1], [1.0, 1.10]);
    rotateY = interpolate(eased, [0, 1], [-1.5, 1.5]); // 绕 Y 轴轻微回旋
    translateY = interpolate(eased, [0, 1], [0, -15]);
    break;

  case 'tension_push': // 紧迫压迫推镜
    scale = interpolate(eased, [0, 1], [1.02, 1.14]);
    translateY = interpolate(eased, [0, 1], [0, -25]);
    break;
}
```

### ③ CSS 3D 透视装配：
```tsx
<div
  style={{
    perspective: 1200,
    transformStyle: 'preserve-3d',
    width: '100%',
    height: '100%',
  }}
>
  <img
    src={imgSrc}
    style={{
      width: '100%',
      height: '100%',
      objectFit: 'cover',
      transform: `scale(${scale}) translate3d(${translateX}px, ${translateY}px, 0) rotateY(${rotateY}deg)`,
      transformOrigin: 'center center',
    }}
  />
</div>
```

---

## 3. 冲击力暴击振动 (Camera Shake / Impact Hit)

在高潮定论、印章重击或枪击音效瞬间，施加 3~6 帧的快速阻尼震颤与白色闪光：

```tsx
// relativeFrame: 碰撞发生后的帧计数
const hitFrame = frame - hitStartFrame;

// 1. 屏幕白闪光（前 3 帧从 0.6 迅速降为 0）
const flashOpacity = interpolate(hitFrame, [0, 3], [0.65, 0], {
  extrapolateRight: 'clamp',
});

// 2. 衰减高频抖动 (Shake)
let shakeX = 0;
let shakeY = 0;
if (hitFrame >= 0 && hitFrame < 8) {
  const shakeDecay = interpolate(hitFrame, [0, 8], [1, 0]);
  shakeX = Math.sin(hitFrame * 2.8) * 16 * shakeDecay;
  shakeY = Math.cos(hitFrame * 3.2) * 12 * shakeDecay;
}

// 应用到顶层根容器：
// transform: `translate(${shakeX}px, ${shakeY}px)`
```

---

## 4. 动态文字视觉强化配方 (Kinetic Typography)

### ① 荧光重点笔刷扫光 (Highlighter Sweep)
让关键词仿佛被马克笔瞬间涂上黄色底色：
```tsx
const highlightWidth = interpolate(frame - wordStart, [0, 8], [0, 100], {
  extrapolateRight: 'clamp',
});

<span style={{ position: 'relative', display: 'inline-block' }}>
  <span
    style={{
      position: 'absolute',
      left: 0,
      bottom: '10%',
      height: '55%',
      width: `${highlightWidth}%`,
      background: 'rgba(255, 222, 89, 0.45)',
      borderRadius: 4,
      zIndex: -1,
    }}
  />
  {word}
</span>
```

### ② 字符逐字弹跳阶梯 (Staggered Letter Bounce)
```tsx
{text.split('').map((char, index) => {
  const charDelay = index * 2; // 每隔 2 帧下一个字起跳
  const charSpring = spring({
    frame: frame - startFrame - charDelay,
    fps,
    config: { damping: 10, stiffness: 200 },
  });
  const translateY = interpolate(charSpring, [0, 1], [30, 0]);
  const opacity = interpolate(charSpring, [0, 1], [0, 1]);

  return (
    <span
      key={index}
      style={{
        display: 'inline-block',
        transform: `translateY(${translateY}px)`,
        opacity,
      }}
    >
      {char}
    </span>
  );
})}
```
