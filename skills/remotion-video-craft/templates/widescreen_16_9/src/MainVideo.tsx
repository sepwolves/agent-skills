import React from 'react';
import { useCurrentFrame } from 'remotion';
import { CinematicFrame } from './components/CinematicFrame';
import { SubtitleLayer } from './components/SubtitleLayer';
import { ChapterPill } from './components/ChapterPill';
import { FilmAtmosphere } from './components/FilmAtmosphere';
import { ShotItem, SubtitleItem } from './types';

const DEMO_SHOTS: ShotItem[] = [
  {
    id: 'shot-01',
    startFrame: 0,
    endFrame: 1800,
    image: 'images/cover.jpg',
    motion: 'dolly_in',
    chapter: '深度调查',
  },
];

const DEMO_SUBTITLES: SubtitleItem[] = [
  {
    id: 'sub-01',
    startFrame: 0,
    endFrame: 90,
    text: '历史并不遥远，真相近在咫尺。',
    keywords: ['真相'],
  },
  {
    id: 'sub-02',
    startFrame: 90,
    endFrame: 180,
    text: '我们将用原始档案还原每一个关键节点。',
    keywords: ['原始档案'],
  },
];

export const MainVideo: React.FC = () => {
  const frame = useCurrentFrame();

  const currentShot =
    DEMO_SHOTS.find((s) => frame >= s.startFrame && frame < s.endFrame) ||
    DEMO_SHOTS[0];

  return (
    <div
      style={{
        position: 'relative',
        width: 1920,
        height: 1080,
        backgroundColor: '#0a0a0f',
        overflow: 'hidden',
      }}
    >
      {/* 1. 视觉镜头层 (16:9 横屏全景运镜) */}
      <CinematicFrame shot={currentShot} />

      {/* 2. 电影氛围层 (胶片质感、微晕影) */}
      <FilmAtmosphere colorTone="cold_noir" />

      {/* 3. 章节浮动指示徽标 */}
      <ChapterPill title={currentShot.chapter} />

      {/* 4. 横屏字幕层 (MarginV=95, 避开底部进度条) */}
      <SubtitleLayer subtitles={DEMO_SUBTITLES} marginV={95} fontSize={46} />
    </div>
  );
};
