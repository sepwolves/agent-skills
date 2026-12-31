import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface KineticTextProps {
  text: string;
  startFrame: number;
  mode?: 'stagger_words' | 'stagger_chars' | 'highlighter_sweep';
  highlightWord?: string;
  color?: string;
  highlightColor?: string;
  fontSize?: number;
}

/**
 * 动效排版强化组件 (KineticText)
 * 提供三种爆款排版动效：
 * 1. 词梯级弹入 (stagger_words)；
 * 2. 逐字弹跳 (stagger_chars)；
 * 3. 荧光马克笔扫过强调 (highlighter_sweep)。
 */
export const KineticText: React.FC<KineticTextProps> = ({
  text,
  startFrame,
  mode = 'stagger_words',
  highlightWord,
  color = '#FFFFFF',
  highlightColor = '#FFDE59',
  fontSize = 58,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const relFrame = Math.max(0, frame - startFrame);

  if (mode === 'highlighter_sweep') {
    const sweepProgress = interpolate(relFrame, [0, 12], [0, 100], {
      extrapolateRight: 'clamp',
    });

    return (
      <span
        style={{
          position: 'relative',
          display: 'inline-block',
          fontSize,
          fontWeight: 900,
          color,
          fontFamily:
            '-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif',
          letterSpacing: 2,
        }}
      >
        <span
          style={{
            position: 'absolute',
            left: 0,
            bottom: '12%',
            height: '48%',
            width: `${sweepProgress}%`,
            background: highlightColor,
            opacity: 0.8,
            borderRadius: 6,
            zIndex: -1,
            boxShadow: `0 0 15px ${highlightColor}`,
          }}
        />
        {text}
      </span>
    );
  }

  // 字符或词分割
  const elements = mode === 'stagger_chars' ? text.split('') : text.split(' ');

  return (
    <div
      style={{
        display: 'inline-flex',
        flexWrap: 'wrap',
        gap: mode === 'stagger_words' ? 14 : 2,
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      {elements.map((el, i) => {
        const delay = i * 2.5;
        const spr = spring({
          frame: relFrame - delay,
          fps,
          config: { damping: 11, stiffness: 220, mass: 0.6 },
        });

        const translateY = interpolate(spr, [0, 1], [40, 0]);
        const scale = interpolate(spr, [0, 1], [0.6, 1.0]);
        const opacity = interpolate(spr, [0, 1], [0, 1]);

        const isHighlighted = highlightWord && el.includes(highlightWord);

        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              transform: `translateY(${translateY}px) scale(${scale})`,
              opacity,
              fontSize,
              fontWeight: 900,
              color: isHighlighted ? highlightColor : color,
              textShadow: isHighlighted
                ? `0 0 20px ${highlightColor}, 0 4px 10px rgba(0,0,0,0.9)`
                : '0 4px 12px rgba(0,0,0,0.85)',
              fontFamily:
                '-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif',
              letterSpacing: 1.5,
            }}
          >
            {el}
          </span>
        );
      })}
    </div>
  );
};
