# `obsidian-gold-motion` Design Tokens & Reusable Remotion Components

可直接复制到 Remotion 工程 `src/obsidianGold/` 目录中使用的设计令牌、SVG 发光滤镜、确定性氛围背景层、横向镜头光斑、3D 透视地面网格与 BPM 节拍工具函数。

---

## 1. Design Tokens & Scene Schema (`tokens.ts`)

```typescript
export const OBSIDIAN_GOLD_TOKENS = {
  colors: {
    voidBase: '#050302',
    voidWarm: '#080504',
    emberNormal: '#2A0E06',
    emberClimax: '#3D1105',
    goldCore: '#FFF0C8',
    goldBright: '#FFB85C',
    goldDeep: '#E86F1F',
    wireframe: '#FF9A45',
    wireframeSoft: '#FFD494',
    crimson: '#FF421F',
    crimsonDeep: '#D92B11',
    ivory: '#F0DFC8',
    champagne: '#C4A88A',
  },
  fonts: {
    displaySerif:
      '"Source Han Serif SC", "Noto Serif SC", "Songti SC", "STSong", "SimSun", serif',
    monoNumeric:
      '"Source Han Serif SC", "Noto Serif SC", "Songti SC", "SimSun", serif',
  },
  glow: {
    goldTextShadow:
      '0 0 18px rgba(255, 168, 64, 0.72), 0 0 42px rgba(232, 111, 31, 0.42)',
    crimsonTextShadow:
      '0 0 16px rgba(255, 66, 31, 0.85), 0 0 36px rgba(217, 43, 17, 0.45)',
    ivoryTextShadow: '0 2px 14px rgba(0, 0, 0, 0.85)',
  },
  canvas: {
    landscape: {
      width: 1920,
      height: 1080,
      fps: 30,
      safe: { top: 90, right: 120, bottom: 90, left: 120 },
    },
    portrait: {
      width: 1080,
      height: 1920,
      fps: 30,
      safe: { top: 160, right: 160, bottom: 460, left: 60 },
    },
  },
} as const;

export type SceneArchetype =
  | 'SilhouetteFlareScene'
  | 'AscensionPedestalScene'
  | 'OrbitTimelineScene'
  | 'CoreEmblemMorphScene'
  | 'TunnelVortexScene'
  | 'ChaosToOrderTextScene'
  | 'PerspectiveGridMetricScene'
  | 'SymmetryMechanismScene'
  | 'ChessboardPlacementScene'
  | 'FrontierWaveGlobeScene'
  | 'CrucibleFlameCloudScene'
  | 'DynastyCarouselAndMonumentScene';

export interface SceneSpec {
  sceneIndex: number;
  sceneId: string;
  archetype: SceneArchetype;
  headline: string;
  subline?: string;
  climax?: boolean;
  startFrame: number;
  endFrame: number;
  durationFrames: number;
  // snake_case aliases for Python/JSON interop & anti-blank-screen safety
  start_frame: number;
  end_frame: number;
  duration_frames: number;
}

/**
 * Quantize a beat index at a given BPM to an exact Remotion frame.
 */
export function bpmToFrame(beatIndex: number, bpm: number, fps = 30): number {
  const secondsPerBeat = 60 / bpm;
  return Math.round(beatIndex * secondsPerBeat * fps);
}

/**
 * Deterministic pseudo-random number in [0, 1) safe for parallel Remotion rendering.
 */
export function seededUnit(seed: number): number {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}
```

---

## 2. SVG Glow Filters & Gradients (`SvgGlowDefs.tsx`)

> 注意：所有 `<filter>` 都显式扩展到 `200%` 边界盒，防止光晕被裁切成方形硬边。

```tsx
import React from 'react';
import { OBSIDIAN_GOLD_TOKENS } from './tokens';

const { goldCore, goldBright, goldDeep, crimson, crimsonDeep } =
  OBSIDIAN_GOLD_TOKENS.colors;

export const SvgGlowDefs: React.FC = () => (
  <defs>
    {/* Hero wireframe neon-gold glow */}
    <filter
      id="goldGlow"
      x="-50%"
      y="-50%"
      width="200%"
      height="200%"
      filterUnits="objectBoundingBox"
    >
      <feGaussianBlur stdDeviation="4" result="blurSoft" />
      <feGaussianBlur stdDeviation="10" result="blurWide" />
      <feMerge>
        <feMergeNode in="blurWide" />
        <feMergeNode in="blurSoft" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>

    {/* Conflict / eye glint / verdict crimson glow */}
    <filter
      id="crimsonGlow"
      x="-60%"
      y="-60%"
      width="220%"
      height="220%"
      filterUnits="objectBoundingBox"
    >
      <feGaussianBlur stdDeviation="5" result="cBlur" />
      <feMerge>
        <feMergeNode in="cBlur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>

    {/* Soft ambient halo for cores and orbs */}
    <filter
      id="softHalo"
      x="-80%"
      y="-80%"
      width="260%"
      height="260%"
      filterUnits="objectBoundingBox"
    >
      <feGaussianBlur stdDeviation="16" />
    </filter>

    <linearGradient id="goldTextGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stopColor={goldCore} />
      <stop offset="48%" stopColor={goldBright} />
      <stop offset="100%" stopColor={goldDeep} />
    </linearGradient>

    <linearGradient id="crimsonGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stopColor={crimsonDeep} />
      <stop offset="50%" stopColor={crimson} />
      <stop offset="100%" stopColor={goldBright} />
    </linearGradient>

    <radialGradient id="flareCoreGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#FFF7DC" stopOpacity="1" />
      <stop offset="28%" stopColor={goldBright} stopOpacity="0.88" />
      <stop offset="62%" stopColor={goldDeep} stopOpacity="0.32" />
      <stop offset="100%" stopColor={goldDeep} stopOpacity="0" />
    </radialGradient>

    <linearGradient id="flareStreakGrad" x1="0%" y1="50%" x2="100%" y2="50%">
      <stop offset="0%" stopColor={goldDeep} stopOpacity="0" />
      <stop offset="35%" stopColor={goldBright} stopOpacity="0.65" />
      <stop offset="50%" stopColor="#FFF7DC" stopOpacity="1" />
      <stop offset="65%" stopColor={goldBright} stopOpacity="0.65" />
      <stop offset="100%" stopColor={goldDeep} stopOpacity="0" />
    </linearGradient>
  </defs>
);
```

---

## 3. Living Ambient Background (`AmbientSilkField.tsx`)

> 性能铁律：环境微粒**不挂 SVG `feGaussianBlur` 滤镜**，全靠确定性三角函数和透明度呼吸驱动，既丝滑又零闪烁。

```tsx
import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { OBSIDIAN_GOLD_TOKENS, seededUnit } from './tokens';

interface AmbientSilkFieldProps {
  climax?: boolean;
  waveCount?: number;
  particleCount?: number;
}

export const AmbientSilkField: React.FC<AmbientSilkFieldProps> = ({
  climax = false,
  waveCount = 5,
  particleCount = 34,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  const { voidBase, emberNormal, emberClimax, wireframeSoft, goldBright } =
    OBSIDIAN_GOLD_TOKENS.colors;

  const particles = useMemo(
    () =>
      Array.from({ length: particleCount }, (_, i) => ({
        x: seededUnit(i * 3.1 + 1),
        y: seededUnit(i * 7.3 + 2),
        size: 3 + seededUnit(i * 11.7 + 3) * 8,
        speed: 0.008 + seededUnit(i * 5.9 + 4) * 0.018,
        phase: seededUnit(i * 13.3 + 5) * Math.PI * 2,
        shape: i % 4, // 0: dot, 1: triangle, 2: square, 3: circle
      })),
    [particleCount]
  );

  const emberColor = climax ? emberClimax : emberNormal;
  const breath = 0.92 + Math.sin(t * 0.8) * 0.08;

  const buildWavePath = (index: number) => {
    const baseY = height * (0.18 + (index / Math.max(waveCount - 1, 1)) * 0.64);
    const amp = 26 + (index % 3) * 18;
    const freq = 0.0024 + index * 0.0004;
    const speed = 0.45 + index * 0.12;
    const steps = 40;
    let d = '';
    for (let s = 0; s <= steps; s++) {
      const px = (s / steps) * width;
      const py =
        baseY +
        Math.sin(px * freq + t * speed + index * 1.4) * amp +
        Math.cos(px * freq * 0.5 - t * speed * 0.7) * (amp * 0.35);
      d += s === 0 ? `M ${px.toFixed(1)} ${py.toFixed(1)}` : ` L ${px.toFixed(1)} ${py.toFixed(1)}`;
    }
    return d;
  };

  return (
    <AbsoluteFill
      style={{
        backgroundColor: voidBase,
        backgroundImage: `radial-gradient(ellipse ${68 * breath}% ${62 * breath}% at 54% 48%, ${emberColor} 0%, ${voidBase} 74%)`,
        overflow: 'hidden',
      }}
    >
      <svg width={width} height={height} style={{ position: 'absolute', inset: 0 }}>
        {/* Undulating translucent silk waves */}
        {Array.from({ length: waveCount }, (_, i) => (
          <path
            key={i}
            d={buildWavePath(i)}
            fill="none"
            stroke={wireframeSoft}
            strokeWidth={i % 2 === 0 ? 1.2 : 0.8}
            strokeOpacity={0.07 + (i % 3) * 0.035}
          />
        ))}

        {/* Deterministic drifting geometric particles (no blur filter for speed) */}
        {particles.map((p, i) => {
          const px = ((p.x + t * p.speed * 0.6) % 1) * width;
          const py =
            ((p.y - t * p.speed * 0.25 + 1) % 1) * height +
            Math.sin(t * 0.9 + p.phase) * 14;
          const alpha = 0.12 + (Math.sin(t * 1.4 + p.phase) * 0.5 + 0.5) * 0.24;
          const rot = (t * 16 + p.phase * 40) % 360;

          if (p.shape === 0) {
            return (
              <circle
                key={i}
                cx={px}
                cy={py}
                r={p.size * 0.28}
                fill={goldBright}
                fillOpacity={alpha * 1.3}
              />
            );
          }
          if (p.shape === 1) {
            const h = p.size;
            return (
              <polygon
                key={i}
                points={`0,${-h * 0.6} ${h * 0.55},${h * 0.45} ${-h * 0.55},${h * 0.45}`}
                transform={`translate(${px} ${py}) rotate(${rot})`}
                fill="none"
                stroke={wireframeSoft}
                strokeWidth={1}
                strokeOpacity={alpha}
              />
            );
          }
          if (p.shape === 2) {
            return (
              <rect
                key={i}
                x={-p.size * 0.4}
                y={-p.size * 0.4}
                width={p.size * 0.8}
                height={p.size * 0.8}
                transform={`translate(${px} ${py}) rotate(${rot})`}
                fill="none"
                stroke={wireframeSoft}
                strokeWidth={1}
                strokeOpacity={alpha}
              />
            );
          }
          return (
            <circle
              key={i}
              cx={px}
              cy={py}
              r={p.size * 0.42}
              fill="none"
              stroke={wireframeSoft}
              strokeWidth={1}
              strokeOpacity={alpha}
            />
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
```

---

## 4. Anamorphic Lens Flare (`AnamorphicLensFlare.tsx`)

用于 `SilhouetteFlareScene` 眼部/焦点爆发、或 `CoreEmblemMorphScene` 合体瞬间。使用前请确保外层 `<svg>` 已挂载 `<SvgGlowDefs />`。

```tsx
import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';

interface AnamorphicLensFlareProps {
  cx: number;
  cy: number;
  triggerFrame?: number;
  scale?: number;
}

export const AnamorphicLensFlare: React.FC<AnamorphicLensFlareProps> = ({
  cx,
  cy,
  triggerFrame = 0,
  scale = 1,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame: Math.max(0, frame - triggerFrame),
    fps,
    config: { damping: 14, stiffness: 120, mass: 0.7 },
  });

  if (frame < triggerFrame) return null;

  const coreR = 96 * scale * progress;
  const streakW = 540 * scale * progress;
  const streakH = 7 * scale;

  return (
    <g style={{ mixBlendMode: 'screen' }} opacity={Math.min(1, progress * 1.15)}>
      <circle cx={cx} cy={cy} r={coreR} fill="url(#flareCoreGrad)" />
      <ellipse
        cx={cx}
        cy={cy}
        rx={streakW * 0.5}
        ry={streakH * 0.5}
        fill="url(#flareStreakGrad)"
      />
      <ellipse
        cx={cx}
        cy={cy}
        rx={streakW * 0.34}
        ry={streakH * 2.2}
        fill="url(#flareStreakGrad)"
        opacity={0.42}
      />
    </g>
  );
};
```

---

## 5. 3D Perspective Grid Floor (`PerspectiveGridFloor.tsx`)

用于 `PerspectiveGridMetricScene`（数据飙升、农桑增长、国力扩张）与 `ChessboardPlacementScene`（透视棋盘铺底）。

```tsx
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { OBSIDIAN_GOLD_TOKENS } from './tokens';

interface PerspectiveGridFloorProps {
  horizonRatio?: number;
  columns?: number;
  rows?: number;
  scrollSpeed?: number; // rows per second
  opacity?: number;
}

export const PerspectiveGridFloor: React.FC<PerspectiveGridFloorProps> = ({
  horizonRatio = 0.42,
  columns = 16,
  rows = 12,
  scrollSpeed = 1.4,
  opacity = 0.55,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const { wireframe, goldDeep } = OBSIDIAN_GOLD_TOKENS.colors;

  const horizonY = height * horizonRatio;
  const vanishX = width * 0.5;
  const scrollPhase = ((frame / fps) * scrollSpeed) % 1;

  return (
    <svg
      width={width}
      height={height}
      style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
    >
      {/* Horizon glow band */}
      <defs>
        <linearGradient id="horizonGlow" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor={goldDeep} stopOpacity="0" />
          <stop offset="50%" stopColor={goldDeep} stopOpacity="0.28" />
          <stop offset="100%" stopColor={goldDeep} stopOpacity="0" />
        </linearGradient>
      </defs>
      <rect
        x={0}
        y={horizonY - 26}
        width={width}
        height={52}
        fill="url(#horizonGlow)"
      />

      {/* Converging vertical rays */}
      {Array.from({ length: columns + 1 }, (_, i) => {
        const norm = (i / columns) * 2 - 1; // -1 to 1
        const bottomX = vanishX + norm * width * 1.15;
        return (
          <line
            key={`v-${i}`}
            x1={vanishX}
            y1={horizonY}
            x2={bottomX}
            y2={height}
            stroke={wireframe}
            strokeWidth={1.1}
            strokeOpacity={opacity * (1 - Math.abs(norm) * 0.35)}
          />
        );
      })}

      {/* Exponentially spaced scrolling horizontal lines */}
      {Array.from({ length: rows }, (_, r) => {
        const linear = (r + scrollPhase) / rows;
        const depth = Math.pow(linear, 2.2); // perspective compression
        const y = horizonY + depth * (height - horizonY);
        return (
          <line
            key={`h-${r}`}
            x1={0}
            y1={y}
            x2={width}
            y2={y}
            stroke={wireframe}
            strokeWidth={0.9 + depth * 0.8}
            strokeOpacity={opacity * Math.min(1, depth * 1.4)}
          />
        );
      })}
    </svg>
  );
};
```
