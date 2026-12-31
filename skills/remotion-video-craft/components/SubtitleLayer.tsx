import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface SubtitleItem {
  id?: string;
  startFrame: number;
  endFrame: number;
  text: string;
  keywords?: string[]; // 触发耀金流光高亮的词汇
}

interface SubtitleLayerProps {
  subtitles: SubtitleItem[];
  marginV?: number; // 9:16 默认 430，16:9 默认 95
  fontSize?: number; // 9:16 默认 54~72，16:9 默认 46~52
}

/**
 * 工业级单行防溢出智能字幕渲染层 (SubtitleLayer)
 * 严格遵循 GEMINI.md 宪法：
 * 1. 同一时间仅显示一行单行字幕；
 * 2. 交互安全区锁定 (9:16 MarginV=430, 16:9 MarginV=95)；
 * 3. 耀金流光重点词高亮 (#FFDE59 / #FFE83C)；
 * 4. 毫秒级弹簧 Pop-In 微动效。
 */
export const SubtitleLayer: React.FC<SubtitleLayerProps> = ({
  subtitles,
  marginV,
  fontSize,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  // 根据画幅宽高比自适应安全边距与字号
  const isVertical = height > width;
  const effectiveMarginV = marginV !== undefined ? marginV : isVertical ? 430 : 95;
  const effectiveFontSize = fontSize !== undefined ? fontSize : isVertical ? 56 : 46;

  const currentSub = subtitles.find(
    (s) => frame >= s.startFrame && frame <= s.endFrame
  );

  if (!currentSub) return null;

  // 入场微弹簧 (Pop-in)
  const elapsed = frame - currentSub.startFrame;
  const popScale = interpolate(elapsed, [0, 5], [0.94, 1.0], {
    extrapolateRight: 'clamp',
  });

  // 重点词高亮渲染引擎
  const renderHighlightedText = (text: string, keywords?: string[]) => {
    if (!keywords || keywords.length === 0) {
      return text;
    }

    const sortedKws = [...keywords].sort((a, b) => b.length - a.length);
    const regex = new RegExp(`(${sortedKws.join('|')})`, 'g');
    const parts = text.split(regex);

    return parts.map((part, index) => {
      const isKw = sortedKws.includes(part);
      if (isKw) {
        return (
          <span
            key={index}
            style={{
              color: '#FFDE59',
              fontWeight: 900,
              textShadow:
                '0 4px 14px rgba(0,0,0,0.95), 0 0 20px rgba(255, 222, 89, 0.45)',
            }}
          >
            {part}
          </span>
        );
      }
      return <span key={index}>{part}</span>;
    });
  };

  return (
    <div
      style={{
        position: 'absolute',
        bottom: effectiveMarginV,
        left: 0,
        width: '100%',
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        paddingLeft: 60,
        paddingRight: 60,
        boxSizing: 'border-box',
        zIndex: 100,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          transform: `scale(${popScale})`,
          transformOrigin: 'center center',
          textAlign: 'center',
          fontFamily:
            '-apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif',
          fontSize: effectiveFontSize,
          fontWeight: 900,
          lineHeight: 1.35,
          color: '#FFFFFF',
          textShadow:
            '0 4px 14px rgba(0,0,0,0.95), 0 0 25px rgba(0,0,0,0.85), 2px 2px 3px #000, -2px -2px 3px #000, 2px -2px 3px #000, -2px 2px 3px #000',
          letterSpacing: '1.2px',
          backgroundColor: 'rgba(10, 10, 16, 0.46)',
          borderRadius: 22,
          padding: '12px 34px',
          border: '1px solid rgba(255, 255, 255, 0.12)',
          backdropFilter: 'blur(8px)',
          boxShadow: '0 8px 32px rgba(0,0,0,0.65)',
          maxWidth: '92%',
          whiteSpace: 'nowrap',
        }}
      >
        {renderHighlightedText(currentSub.text, currentSub.keywords)}
      </div>
    </div>
  );
};
