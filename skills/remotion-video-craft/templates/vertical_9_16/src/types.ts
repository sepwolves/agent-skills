export type MotionType =
  | 'zoom_in'
  | 'zoom_out'
  | 'pan_left'
  | 'pan_right'
  | 'dolly_in'
  | 'tension_push'
  | 'static';

export interface ShotItem {
  id: string;
  startFrame: number;
  endFrame: number;
  image: string; // 相对 public/ 目录的相对路径
  motion?: MotionType;
  chapter?: string;
  isFull?: boolean;
}

export interface SubtitleItem {
  id?: string;
  startFrame: number;
  endFrame: number;
  text: string;
  keywords?: string[];
}
