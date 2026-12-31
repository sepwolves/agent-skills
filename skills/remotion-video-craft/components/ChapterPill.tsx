import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface ChapterPillProps {
  title?: string;
  chapterIndex?: number;
  totalChapters?: number;
}

/**
 * 悬浮磨砂玻璃呼吸脉冲章节胶囊徽标 (ChapterPill)
 * 标示当前章节进度与核心看点，增强短视频的结构感与知识留存。
 */
export const ChapterPill: React.FC<ChapterPillProps> = ({
  title,
  chapterIndex,
  totalChapters,
}) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();

  if (!title) return null;

  const entrance = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 120 },
  });

  return (
    <div
      style={{
        position: 'absolute',
        top: 48,
        left: 48,
        display: 'flex',
        alignItems: 'center',
        gap: 12,
        padding: '10px 22px',
        borderRadius: 30,
        background: 'rgba(12, 16, 26, 0.78)',
        backdropFilter: 'blur(16px)',
        border: '1px solid rgba(255, 222, 89, 0.35)',
        boxShadow: '0 8px 32px rgba(0, 0, 0, 0.55)',
        transform: `translateY(${(1 - entrance) * -30}px)`,
        opacity: entrance,
        zIndex: 40,
        pointerEvents: 'none',
      }}
    >
      {/* 呼吸脉冲黄光小圆点 */}
      <div
        style={{
          width: 10,
          height: 10,
          borderRadius: '50%',
          background: '#FFE83C',
          boxShadow: '0 0 12px #FFE83C',
          opacity: 0.65 + 0.35 * Math.sin(frame / 8),
        }}
      />

      {/* 章节序号 */}
      {chapterIndex !== undefined && (
        <span
          style={{
            fontFamily:
              '-apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif',
            fontSize: 16,
            fontWeight: 900,
            color: '#FFE83C',
            letterSpacing: 2,
          }}
        >
          {totalChapters ? `ACT ${chapterIndex}/${totalChapters}` : `ACT 0${chapterIndex}`}
        </span>
      )}

      {/* 章节标题 */}
      <span
        style={{
          fontFamily:
            '-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif',
          fontSize: 18,
          fontWeight: 800,
          letterSpacing: 1.5,
          color: '#FFFFFF',
          textShadow: '0 2px 8px rgba(0, 0, 0, 0.8)',
        }}
      >
        {title}
      </span>
    </div>
  );
};
