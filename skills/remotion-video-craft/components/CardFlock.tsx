import React from 'react';
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export interface CardItem {
  id: string;
  image: string;
  title: string;
  badge?: string;
}

export interface CardFlockProps {
  startFrame: number;
  endFrame: number;
  cards: CardItem[];
}

/**
 * 3D 卡牌层叠扇形展开动效 (CardFlock)
 * 适用于人物群像排比、多件珍宝文物连发展示、案件涉案人员列阵。
 */
export const CardFlock: React.FC<CardFlockProps> = ({
  startFrame,
  endFrame,
  cards,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  if (frame < startFrame || frame > endFrame) return null;

  const relFrame = frame - startFrame;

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
        zIndex: 35,
        perspective: 1400,
        pointerEvents: 'none',
      }}
    >
      {cards.map((card, index) => {
        // 每个卡牌延后 4 帧依次飞入扇形展开
        const cardDelay = index * 4;
        const spr = spring({
          frame: relFrame - cardDelay,
          fps,
          config: { damping: 13, stiffness: 140 },
        });

        const total = cards.length;
        const middle = (total - 1) / 2;
        const offsetIndex = index - middle;

        // 扇形角度与水平间距
        const targetRotateZ = offsetIndex * 7;
        const targetTranslateX = offsetIndex * 130;
        const targetTranslateY = Math.abs(offsetIndex) * 20;

        const currentRotateZ = interpolate(spr, [0, 1], [0, targetRotateZ]);
        const currentTranslateX = interpolate(spr, [0, 1], [0, targetTranslateX]);
        const currentTranslateY = interpolate(spr, [0, 1], [80, targetTranslateY]);
        const scale = interpolate(spr, [0, 1], [0.75, 1.0]);
        const opacity = interpolate(spr, [0, 1], [0, 1]);

        return (
          <div
            key={card.id}
            style={{
              position: 'absolute',
              width: 380,
              height: 540,
              borderRadius: 18,
              overflow: 'hidden',
              backgroundColor: '#161824',
              border: '2px solid rgba(255, 222, 89, 0.4)',
              boxShadow: '0 20px 50px rgba(0,0,0,0.85)',
              transform: `translateX(${currentTranslateX}px) translateY(${currentTranslateY}px) rotateZ(${currentRotateZ}deg) scale(${scale})`,
              opacity,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <div style={{ flex: 1, overflow: 'hidden' }}>
              <Img
                src={staticFile(card.image)}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
            </div>
            <div
              style={{
                padding: '12px 16px',
                background: 'rgba(10, 12, 20, 0.92)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <span
                style={{
                  fontSize: 22,
                  fontWeight: 800,
                  color: '#FFFFFF',
                  letterSpacing: 1.2,
                }}
              >
                {card.title}
              </span>
              {card.badge && (
                <span
                  style={{
                    fontSize: 14,
                    fontWeight: 700,
                    color: '#FFDE59',
                    border: '1px solid #FFDE59',
                    borderRadius: 10,
                    padding: '2px 8px',
                  }}
                >
                  {card.badge}
                </span>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
};
