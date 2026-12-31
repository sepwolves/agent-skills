import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';

export type AtmosphereTone =
  | 'warm_vintage'  // 暖金复古（历史传奇、富贵华服）
  | 'cold_noir'      // 冷冽悬疑（政变阴谋、残酷现实）
  | 'egypt_gold'     // 奢华耀金（埃及艳后、顶级权势）
  | 'cyber_alert'    // 赛博警报（暴跌破产、现代反差）
  | 'default';

export interface FilmAtmosphereProps {
  colorTone?: AtmosphereTone;
  grainIntensity?: number; // 0.0 ~ 1.0
  vignetteDarkness?: number; // 0.0 ~ 1.0
}

/**
 * 胶片颗粒 / 投影频闪 / 晕影暗角与情绪滤镜氛围层 (FilmAtmosphere)
 * 纯 CSS 实现，零外部重资产依赖，带来电影母带级质感。
 */
export const FilmAtmosphere: React.FC<FilmAtmosphereProps> = ({
  colorTone = 'default',
  grainIntensity = 0.07,
  vignetteDarkness = 0.45,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // 1. 模拟老放映机轻微光线频闪 (Flicker)
  const flicker = 1.0 + (Math.sin(frame * 1.8) * 0.015 + Math.cos(frame * 3.4) * 0.01);

  // 2. 情绪色调调色板配置
  let toneOverlayColor = 'transparent';
  let blendMode: React.CSSProperties['mixBlendMode'] = 'normal';

  switch (colorTone) {
    case 'warm_vintage':
      toneOverlayColor = 'rgba(215, 140, 50, 0.12)';
      blendMode = 'color-burn';
      break;
    case 'cold_noir':
      toneOverlayColor = 'rgba(30, 80, 160, 0.14)';
      blendMode = 'hard-light';
      break;
    case 'egypt_gold':
      toneOverlayColor = 'rgba(255, 190, 40, 0.14)';
      blendMode = 'overlay';
      break;
    case 'cyber_alert':
      toneOverlayColor = 'rgba(220, 20, 40, 0.15)';
      blendMode = 'multiply';
      break;
    default:
      toneOverlayColor = 'transparent';
      break;
  }

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width,
        height,
        pointerEvents: 'none',
        zIndex: 80,
      }}
    >
      {/* 情绪调色层 */}
      {toneOverlayColor !== 'transparent' && (
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            width: '100%',
            height: '100%',
            backgroundColor: toneOverlayColor,
            mixBlendMode: blendMode,
            filter: `brightness(${flicker})`,
          }}
        />
      )}

      {/* 经典晕影暗角 (Vignette) */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          background: `radial-gradient(circle at center, transparent 40%, rgba(5, 5, 10, ${vignetteDarkness}) 100%)`,
        }}
      />

      {/* 极简轻量噪点仿古微颗粒 (SVG Noise Filter) */}
      <svg
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          opacity: grainIntensity,
          mixBlendMode: 'overlay',
        }}
      >
        <filter id="film-grain">
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.8"
            numOctaves="3"
            stitchTiles="stitch"
          />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#film-grain)" />
      </svg>
    </div>
  );
};
