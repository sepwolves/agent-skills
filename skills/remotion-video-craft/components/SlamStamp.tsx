import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface SlamStampProps {
  startFrame: number;
  endFrame: number;
  tag: string;
  title: string;
  subtitle?: string;
  colorScheme?: 'red' | 'amber' | 'scarlet' | 'purple' | 'gold';
  angle?: number;
}

/**
 * 戏剧性定性印章下砸动效 (SlamStamp)
 * 适用于全片 40%~60% 黄金高潮、颠覆性真相揭晓、打脸瞬间。
 * 包含：
 * 1. 物理弹簧下砸回弹；
 * 2. 0~3 帧全屏白闪暴击 (Flash Hit)；
 * 3. 动态倾角立体阴影与金边光效。
 */
export const SlamStamp: React.FC<SlamStampProps> = ({
  startFrame,
  endFrame,
  tag,
  title,
  subtitle,
  colorScheme = 'red',
  angle = -6,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  if (frame < startFrame || frame > endFrame) return null;

  const relFrame = frame - startFrame;

  // 物理弹性下砸
  const spr = spring({
    frame: relFrame,
    fps,
    config: { damping: 10, stiffness: 240, mass: 0.8 },
  });

  const scale = interpolate(spr, [0, 1], [2.4, 1.0]);
  const opacity = interpolate(relFrame, [0, 2], [0, 1], {
    extrapolateRight: 'clamp',
  });

  // 前 3 帧高能白闪
  const flashOpacity = interpolate(relFrame, [0, 3], [0.65, 0], {
    extrapolateRight: 'clamp',
  });

  let bgColor = 'rgba(190, 20, 30, 0.94)';
  let borderColor = '#FFD700';
  let glowColor = 'rgba(255, 30, 30, 0.8)';

  if (colorScheme === 'amber') {
    bgColor = 'rgba(200, 120, 10, 0.94)';
    borderColor = '#FFF5B8';
    glowColor = 'rgba(255, 170, 0, 0.8)';
  } else if (colorScheme === 'scarlet') {
    bgColor = 'rgba(150, 10, 25, 0.96)';
    borderColor = '#FF6B6B';
    glowColor = 'rgba(230, 30, 60, 0.8)';
  } else if (colorScheme === 'purple') {
    bgColor = 'rgba(90, 20, 120, 0.95)';
    borderColor = '#FFDF79';
    glowColor = 'rgba(180, 50, 220, 0.7)';
  } else if (colorScheme === 'gold') {
    bgColor = 'rgba(160, 110, 20, 0.95)';
    borderColor = '#FFE83C';
    glowColor = 'rgba(255, 220, 60, 0.8)';
  }

  return (
    <>
      {/* 1. 瞬间白闪光效 */}
      {flashOpacity > 0 && (
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            width,
            height,
            backgroundColor: '#ffffff',
            opacity: flashOpacity,
            zIndex: 120,
            pointerEvents: 'none',
          }}
        />
      )}

      {/* 2. 居中印章主体 */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width,
          height,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          zIndex: 110,
          pointerEvents: 'none',
        }}
      >
        <div
          style={{
            transform: `scale(${scale}) rotate(${angle}deg)`,
            transformOrigin: 'center center',
            opacity,
            backgroundColor: bgColor,
            border: `4px solid ${borderColor}`,
            borderRadius: 20,
            padding: '24px 44px',
            boxShadow: `0 20px 60px rgba(0,0,0,0.8), 0 0 40px ${glowColor}`,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 10,
            maxWidth: '85%',
          }}
        >
          {/* 小标签微标 */}
          <div
            style={{
              fontFamily:
                '-apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif',
              fontSize: 26,
              fontWeight: 800,
              color: borderColor,
              letterSpacing: 3,
              textTransform: 'uppercase',
            }}
          >
            {tag}
          </div>

          {/* 核心大标题 */}
          <div
            style={{
              fontFamily:
                '-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif',
              fontSize: 54,
              fontWeight: 900,
              color: '#FFFFFF',
              letterSpacing: 2,
              textAlign: 'center',
              textShadow: '0 4px 15px rgba(0,0,0,0.9)',
              lineHeight: 1.25,
            }}
          >
            {title}
          </div>

          {/* 辅助说明副标 */}
          {subtitle && (
            <div
              style={{
                fontFamily:
                  '-apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif',
                fontSize: 24,
                fontWeight: 600,
                color: 'rgba(255, 255, 255, 0.88)',
                letterSpacing: 1.5,
                textAlign: 'center',
              }}
            >
              {subtitle}
            </div>
          )}
        </div>
      </div>
    </>
  );
};
