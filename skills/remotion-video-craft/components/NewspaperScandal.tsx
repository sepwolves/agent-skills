import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface NewspaperScandalProps {
  startFrame: number;
  endFrame: number;
  headline: string;
  sourceDate: string;
  subdeck?: string;
  highlightText?: string;
}

/**
 * 绝密历史档案 / 爆款报刊头条微距视差呈现 (NewspaperScandal)
 * 具备纸质纹理仿真、复古泛黄、印泥红章与红笔画圈圈出的绝密证据。
 */
export const NewspaperScandal: React.FC<NewspaperScandalProps> = ({
  startFrame,
  endFrame,
  headline,
  sourceDate,
  subdeck,
  highlightText,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  if (frame < startFrame || frame > endFrame) return null;

  const relFrame = frame - startFrame;

  // 报纸从远处旋转飞入定格
  const entrance = spring({
    frame: relFrame,
    fps,
    config: { damping: 14, stiffness: 160 },
  });

  const scale = interpolate(entrance, [0, 1], [0.82, 1.0]);
  const rotate = interpolate(entrance, [0, 1], [4, -1.5]);
  const opacity = interpolate(entrance, [0, 1], [0, 1]);

  // 后续缓慢微推
  const slowPush = interpolate(relFrame, [0, Math.max(1, endFrame - startFrame)], [1.0, 1.04]);

  // 红笔圈出动画 (第 15 帧开始画圈)
  const circleProgress = interpolate(relFrame, [15, 30], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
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
        zIndex: 50,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          width: width * 0.88,
          maxWidth: 950,
          background: 'linear-gradient(135deg, #f4ecd8 0%, #e8dcbe 100%)',
          color: '#1a1816',
          borderRadius: 8,
          padding: '36px 42px',
          boxShadow: '0 25px 70px rgba(0,0,0,0.85), inset 0 0 40px rgba(120, 90, 40, 0.25)',
          border: '1px solid #d4c5a3',
          transform: `scale(${scale * slowPush}) rotate(${rotate}deg)`,
          opacity,
          display: 'flex',
          flexDirection: 'column',
          gap: 14,
        }}
      >
        {/* 报纸顶栏 */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            borderBottom: '3px double #333',
            paddingBottom: 10,
            fontSize: 16,
            fontWeight: 800,
            letterSpacing: 2,
            fontFamily: 'serif',
          }}
        >
          <span>★ 历史绝密绝版特刊 ★</span>
          <span>{sourceDate}</span>
          <span>VOL. 9812</span>
        </div>

        {/* 核心特大标题 */}
        <div
          style={{
            fontSize: 48,
            fontWeight: 900,
            lineHeight: 1.25,
            letterSpacing: 1.5,
            textAlign: 'center',
            fontFamily: '"Songti SC", "SimSun", serif',
            color: '#0d0d0d',
            textShadow: '1px 1px 0px rgba(0,0,0,0.15)',
          }}
        >
          {headline}
        </div>

        {/* 副标题 */}
        {subdeck && (
          <div
            style={{
              fontSize: 20,
              fontWeight: 700,
              textAlign: 'center',
              color: '#3a352f',
              borderTop: '1px solid #999',
              borderBottom: '1px solid #999',
              padding: '6px 0',
            }}
          >
            {subdeck}
          </div>
        )}

        {/* 证据段落与手绘红笔圈 */}
        {highlightText && (
          <div
            style={{
              position: 'relative',
              fontSize: 22,
              lineHeight: 1.6,
              color: '#2b2620',
              marginTop: 10,
              padding: '12px 18px',
              background: 'rgba(0,0,0,0.03)',
              borderRadius: 6,
            }}
          >
            <span>“{highlightText}”</span>

            {/* 动态手绘红圈 SVG */}
            <svg
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: '100%',
                overflow: 'visible',
                pointerEvents: 'none',
              }}
            >
              <ellipse
                cx="50%"
                cy="50%"
                rx="48%"
                ry="44%"
                fill="none"
                stroke="#c92a2a"
                strokeWidth="4"
                strokeDasharray="1000"
                strokeDashoffset={1000 * (1 - circleProgress)}
                transform="rotate(-2 200 50)"
                style={{ opacity: 0.85 }}
              />
            </svg>
          </div>
        )}
      </div>
    </div>
  );
};
