import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';

export interface DataCounterProps {
  startFrame: number;
  endFrame: number;
  fromValue: number;
  toValue: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  label?: string;
  color?: string;
  fontSize?: number;
}

/**
 * 动态数值跳动与数据看板组件 (DataCounter)
 * 适用于财经大宗商品涨跌、历史战争兵力伤亡对比、国库白银损耗等量化冲击。
 */
export const DataCounter: React.FC<DataCounterProps> = ({
  startFrame,
  endFrame,
  fromValue,
  toValue,
  prefix = '',
  suffix = '',
  decimals = 0,
  label,
  color = '#FFE83C',
  fontSize = 72,
}) => {
  const frame = useCurrentFrame();

  const relFrame = Math.max(0, frame - startFrame);
  const duration = Math.max(1, endFrame - startFrame);
  const progress = Math.min(1, relFrame / duration);

  // 四次方缓出 (Ease-out Quart)
  const eased = 1 - Math.pow(1 - progress, 4);

  const currentValue = interpolate(eased, [0, 1], [fromValue, toValue]);

  const formattedNumber = currentValue.toLocaleString('en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 8,
      }}
    >
      {label && (
        <span
          style={{
            fontSize: 22,
            fontWeight: 700,
            color: 'rgba(255, 255, 255, 0.75)',
            letterSpacing: 2,
          }}
        >
          {label}
        </span>
      )}
      <div
        style={{
          fontFamily:
            '-apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", sans-serif',
          fontSize,
          fontWeight: 900,
          color,
          letterSpacing: 1.5,
          textShadow: `0 0 25px ${color}88, 0 6px 16px rgba(0,0,0,0.9)`,
          display: 'flex',
          alignItems: 'baseline',
          gap: 4,
        }}
      >
        {prefix && <span style={{ fontSize: fontSize * 0.55 }}>{prefix}</span>}
        <span>{formattedNumber}</span>
        {suffix && <span style={{ fontSize: fontSize * 0.55 }}>{suffix}</span>}
      </div>
    </div>
  );
};
