import React from 'react';
import { Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export type MotionType =
  | 'zoom_in'
  | 'zoom_out'
  | 'pan_left'
  | 'pan_right'
  | 'dolly_in'
  | 'tension_push'
  | 'static';

export interface ShotItem {
  id?: string;
  startFrame: number;
  endFrame: number;
  image: string; // 相对 public/ 目录的路径
  motion?: MotionType;
  chapter?: string;
  isFull?: boolean; // 是否全屏覆盖
}

interface CinematicFrameProps {
  shot: ShotItem;
}

/**
 * 2.5D 电影级视差呼吸运镜层 (CinematicFrame)
 * 采用双层渲染结构：
 * - 底层：等比缩放 + 深度高斯虚化 (Blur Bokeh)，彻底消除两侧黑边；
 * - 顶层：余弦缓动 (Cosine Easing) 呼吸运镜 + 3D 微倾透视 (Dolly In Tilt)。
 */
export const CinematicFrame: React.FC<CinematicFrameProps> = ({ shot }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const duration = Math.max(1, shot.endFrame - shot.startFrame);
  const currentInShot = Math.max(0, Math.min(duration, frame - shot.startFrame));
  const rawProgress = currentInShot / duration;

  // 余弦平滑缓动因子：起步缓、中间匀速、结尾缓
  const progress = (1 - Math.cos(rawProgress * Math.PI)) / 2;

  // 1. 全屏铺满模式 (Full Cover)
  if (shot.isFull) {
    const fullScale = interpolate(progress, [0, 1], [1.0, 1.05], {
      extrapolateRight: 'clamp',
    });
    return (
      <div style={{ position: 'absolute', width, height, overflow: 'hidden' }}>
        <Img
          src={staticFile(shot.image)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${fullScale})`,
            transformOrigin: 'center center',
          }}
        />
      </div>
    );
  }

  // 2. 6 大运镜数学计算
  let scale = 1.0;
  let translateX = 0;
  let translateY = 0;
  let rotateY = 0;

  switch (shot.motion || 'zoom_in') {
    case 'zoom_in':
      scale = interpolate(progress, [0, 1], [1.0, 1.08]);
      break;
    case 'zoom_out':
      scale = interpolate(progress, [0, 1], [1.08, 1.0]);
      break;
    case 'pan_left':
      scale = 1.06;
      translateX = interpolate(progress, [0, 1], [35, -35]);
      break;
    case 'pan_right':
      scale = 1.06;
      translateX = interpolate(progress, [0, 1], [-35, 35]);
      break;
    case 'dolly_in':
      scale = interpolate(progress, [0, 1], [1.0, 1.10]);
      rotateY = interpolate(progress, [0, 1], [-1.5, 1.5]);
      translateY = interpolate(progress, [0, 1], [0, -12]);
      break;
    case 'tension_push':
      scale = interpolate(progress, [0, 1], [1.01, 1.14]);
      translateY = interpolate(progress, [0, 1], [0, -20]);
      break;
    case 'static':
    default:
      scale = interpolate(progress, [0, 1], [1.0, 1.03]);
      break;
  }

  // 底层虚化背景慢速膨胀
  const bgScale = interpolate(progress, [0, 1], [1.12, 1.22]);

  return (
    <div
      style={{
        position: 'absolute',
        width,
        height,
        overflow: 'hidden',
        backgroundColor: '#0a0a0f',
      }}
    >
      {/* 1. 底层：景深模糊微光背景 */}
      <div
        style={{
          position: 'absolute',
          top: -20,
          left: -20,
          right: -20,
          bottom: -20,
          overflow: 'hidden',
          filter: 'blur(38px) brightness(0.68) saturate(1.2)',
          transform: `scale(${bgScale})`,
          zIndex: 1,
        }}
      >
        <Img
          src={staticFile(shot.image)}
          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
        />
      </div>

      {/* 2. 顶层：主体视差聚焦与 3D 运镜 */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          zIndex: 2,
          perspective: 1200,
        }}
      >
        <div
          style={{
            width: '100%',
            height: '100%',
            transform: `scale(${scale}) translate3d(${translateX}px, ${translateY}px, 0) rotateY(${rotateY}deg)`,
            transformOrigin: 'center center',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
          }}
        >
          <Img
            src={staticFile(shot.image)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'contain',
              boxShadow: '0 12px 60px rgba(0,0,0,0.85)',
            }}
          />
        </div>
      </div>
    </div>
  );
};
