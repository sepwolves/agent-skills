import React from 'react';
import { Composition } from 'remotion';
import { MainVideo } from './MainVideo';

export const Root: React.FC = () => {
  return (
    <Composition
      id="MainVideo"
      component={MainVideo}
      durationInFrames={1800} // 默认 60 秒 (30fps)
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
