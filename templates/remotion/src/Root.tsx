import React from "react";
import { Composition } from "remotion";
import { Video, totalFrames } from "./Scenes";

const FPS = 30;
// 기본: public/voice.wav 와 public/subtitles.srt 를 함께 넣어 렌더 (없으면 --props 로 끄기)
const defaults = { withAudio: true, withSubtitles: true };

export const RemotionRoot: React.FC = () => (
  <>
    {/* 롱폼 16:9 */}
    <Composition id="Main" component={Video} fps={FPS} width={1920} height={1080}
      durationInFrames={totalFrames(FPS)} defaultProps={defaults} />
    {/* 쇼츠·릴스 9:16 */}
    <Composition id="Vertical" component={Video} fps={FPS} width={1080} height={1920}
      durationInFrames={totalFrames(FPS)} defaultProps={defaults} />
  </>
);
