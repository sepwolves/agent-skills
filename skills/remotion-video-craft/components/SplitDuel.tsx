import React from 'react';
import { Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export interface SplitDuelProps {
  startFrame: number;
  endFrame: number;
  leftImage: string;
  rightImage: string;
  leftLabel: string;
  rightLabel: string;
  splitOrientation?: 'vertical' | 'horizontal'; // 左右分屏 or 上下分屏
}

/**
 * 冰与火对决 / 历史反差双重视角分屏蒙太奇 (SplitDuel)
 * 具备动态切入分割线、金光流转撞色、双侧独立呼吸缓动。
 */
export const SplitDuel: React.FC<SplitDuelProps> = ({
  startFrame,
  endFrame,
  leftImage,
  rightImage,
  leftLabel,
  rightLabel,
  splitOrientation = 'vertical',
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  if (frame < startFrame || frame > endFrame) return null;

  const relFrame = frame - startFrame;
  const duration = Math.max(1, endFrame - startFrame);
  const progress = relFrame / duration;

  // 两侧画面反向微动
  const leftScale = interpolate(progress, [0, 1], [1.0, 1.08]);
  const rightScale = interpolate(progress, [0, 1], [1.08, 1.0]);

  // 分割线发光流光
  const dividerGlow = 0.5 + 0.5 * Math.sin(relFrame / 6);

  const isVertical = splitOrientation === 'vertical';

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width,
        height,
        display: 'flex',
        flexDirection: isVertical ? 'row' : 'column',
        overflow: 'hidden',
        zIndex: 20,
      }}
    >
      {/* 1. 左侧 / 上侧视角 */}
      <div
        style={{
          position: 'relative',
          flex: 1,
          overflow: 'hidden',
        }}
      >
        <Img
          src={staticFile(leftImage)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${leftScale})`,
            transformOrigin: 'center center',
          }}
        />
        {/* 标签 */}
        <div
          style={{
            position: 'absolute',
            top: 40,
            left: 36,
            background: 'rgba(20, 20, 30, 0.78)',
            border: '2px solid #38bdf8',
            color: '#38bdf8',
            padding: '8px 20px',
            borderRadius: 20,
            fontWeight: 800,
            fontSize: 24,
            letterSpacing: 2,
            boxShadow: '0 4px 20px rgba(0,0,0,0.6)',
          }}
        >
          {leftLabel}
        </div>
      </div>

      {/* 2. 中间金光分割线 */}
      <div
        style={{
          position: 'relative',
          width: isVertical ? 6 : '100%',
          height: isVertical ? '100%' : 6,
          background: '#FFE83C',
          boxShadow: `0 0 ${16 + dividerGlow * 12}px #FFE83C`,
          zIndex: 30,
        }}
      />

      {/* 3. 右侧 / 下侧视角 */}
      <div
        style={{
          position: 'relative',
          flex: 1,
          overflow: 'hidden',
        }}
      >
        <Img
          src={staticFile(rightImage)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${rightScale})`,
            transformOrigin: 'center center',
          }}
        />
        {/* 标签 */}
        <div
          style={{
            position: 'absolute',
            top: 40,
            right: 36,
            background: 'rgba(30, 15, 20, 0.78)',
            border: '2px solid #ef4444',
            color: '#ef4444',
            padding: '8px 20px',
            borderRadius: 20,
            fontWeight: 800,
            fontSize: 24,
            letterSpacing: 2,
            boxShadow: '0 4px 20px rgba(0,0,0,0.6)',
          }}
        >
          {rightLabel}
        </div>
      </div>
    </div>
  );
};
