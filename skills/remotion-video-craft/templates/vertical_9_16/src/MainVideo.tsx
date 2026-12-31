import React from 'react';
import { Audio, staticFile, useCurrentFrame } from 'remotion';
import { CinematicFrame } from './components/CinematicFrame';
import { SubtitleLayer } from './components/SubtitleLayer';
import { ChapterPill } from './components/ChapterPill';
import { FilmAtmosphere } from './components/FilmAtmosphere';
import { ShotItem, SubtitleItem } from './types';

// 示例数据（实际项目中由 data.ts 引入）
const DEMO_SHOTS: ShotItem[] = [
  {
    id: 'shot-01',
    startFrame: 0,
    endFrame: 1800,
    image: 'images/cover.jpg',
    motion: 'zoom_in',
    chapter: '绝密档案',
  },
];

const DEMO_SUBTITLES: SubtitleItem[] = [
  {
    id: 'sub-01',
    startFrame: 0,
    endFrame: 90,
    text: '你以为历史的真相就写在书本上？',
    keywords: ['真相'],
  },
  {
    id: 'sub-02',
    startFrame: 90,
    endFrame: 180,
    text: '真实的故事比小说还要惊心动魄。',
    keywords: ['惊心动魄'],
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
        width: 1080,
        height: 1920,
        backgroundColor: '#0a0a0f',
        overflow: 'hidden',
      }}
    >
      {/* 1. 音频层 (配音 + 背景音) */}
      {/* <Audio src={staticFile('audio/voiceover.mp3')} /> */}

      {/* 2. 视觉镜头层 (2.5D 视差呼吸运镜) */}
      <CinematicFrame shot={currentShot} />

      {/* 3. 电影氛围层 (胶片颗粒、调色、暗角) */}
      <FilmAtmosphere colorTone="warm_vintage" />

      {/* 4. 章节浮动胶囊 */}
      <ChapterPill title={currentShot.chapter} />

      {/* 5. 逐字字幕层 (MarginV=430) */}
      <SubtitleLayer subtitles={DEMO_SUBTITLES} marginV={430} />
    </div>
  );
};
