/**
 * 장면 컴포넌트 4종(텍스트·숫자·막대·이미지) + 장면 표(scenes.json)대로 배치하는 Video.
 * scenes.json 은 tools/make_scenes.py 가 대본·받아쓰기로 만들어 줍니다 (손으로 고쳐도 됨).
 * 음성은 public/voice.wav, 자막은 public/subtitles.srt (Subtitles.tsx).
 * 색·글꼴은 맨 위 THEME 만 바꾸면 전체에 적용됩니다.
 */
import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import scenes from "./scenes.json";
import { Subtitles } from "./Subtitles";

const THEME = {
  bg: "#0E0E10",
  fg: "#FFFFFF",
  accent: "#FF6B35",
  mute: "#9AA0A6",
  font: "Pretendard, 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif",
};

type Scene =
  | { start: number; end: number; type: "text"; text: string; sub?: string }
  | { start: number; end: number; type: "number"; value: string; label: string }
  | {
      start: number;
      end: number;
      type: "bar";
      title: string;
      data: [string, number][];
    }
  | {
      start: number;
      end: number;
      type: "image";
      /** public/ 안의 파일 이름 (예: capture.png) */
      src: string;
      caption?: string;
      /** zoom: 천천히 확대(기본) · scroll: 긴 캡처를 위에서 아래로 */
      motion?: "zoom" | "scroll";
    };

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 소제목·질문 카드: 아래에서 살짝 올라오며 등장 */
export const TextCard: React.FC<{ text: string; sub?: string }> = ({
  text,
  sub,
}) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const v = height > width;
  const y = interpolate(f, [0, 8], [30, 0], clamp);
  return (
    <AbsoluteFill
      style={{ justifyContent: "center", alignItems: "center", padding: v ? 80 : 120, paddingBottom: v ? 520 : 200 }}
    >
      <div
        style={{
          transform: `translateY(${y}px)`,
          opacity: interpolate(f, [0, 6], [0, 1], clamp),
          textAlign: "center",
        }}
      >
        <div style={{ fontSize: v ? 96 : 110, fontWeight: 800, lineHeight: 1.2, wordBreak: "keep-all" }}>
          {text}
        </div>
        {sub ? (
          <div style={{ fontSize: v ? 44 : 48, color: THEME.mute, marginTop: 30, wordBreak: "keep-all" }}>
            {sub}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** 숫자 카드: 말하는 순간 바로, 튀어나오듯 */
export const NumberCard: React.FC<{ value: string; label: string }> = ({
  value,
  label,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 12 } });
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 180 }}>
      <div
        style={{
          fontSize: 240,
          fontWeight: 900,
          color: THEME.accent,
          transform: `scale(${0.7 + 0.3 * s})`,
        }}
      >
        {value}
      </div>
      <div style={{ fontSize: 56, color: THEME.mute, maxWidth: "80%", textAlign: "center", wordBreak: "keep-all" }}>{label}</div>
    </AbsoluteFill>
  );
};

/** 막대 차트: 막대가 차례로 자라고, 값은 바로 표시 */
export const BarChart: React.FC<{
  title: string;
  data: [string, number][];
}> = ({ title, data }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const v = height > width;
  const max = Math.max(...data.map((d) => d[1]));
  return (
    <AbsoluteFill style={{ padding: v ? "420px 70px" : "110px 160px" }}>
      <div style={{ fontSize: 60, fontWeight: 800, marginBottom: 60 }}>
        {title}
      </div>
      {data.map(([k, v], i) => {
        const g = interpolate(f, [i * 5, i * 5 + 12], [0, 1], clamp);
        const top = v === max;
        return (
          <div
            key={k}
            style={{ display: "flex", alignItems: "center", marginBottom: 40 }}
          >
            <div style={{ minWidth: 120, marginRight: 20, fontSize: 54, fontWeight: 700 }}>{k}</div>
            <div
              style={{
                height: 90,
                width: `${(v / max) * 70 * g}%`,
                background: top ? THEME.accent : "#3A3F47",
                borderRadius: 12,
              }}
            />
            <div
              style={{
                fontSize: 54,
                fontWeight: 800,
                marginLeft: 24,
                color: top ? THEME.accent : THEME.fg,
              }}
            >
              {v}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** 이미지·화면 캡처: 가만히 두지 않고 천천히 확대(zoom)하거나 위→아래로 훑기(scroll) */
export const ImageCard: React.FC<{
  src: string;
  caption?: string;
  motion?: "zoom" | "scroll";
}> = ({ src, caption, motion = "zoom" }) => {
  const f = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const v = height > width;
  const p = interpolate(f, [0, Math.max(1, durationInFrames - 1)], [0, 1], clamp);
  const scale = motion === "zoom" ? 1 + 0.12 * p : 1;
  const pos = motion === "scroll" ? `50% ${Math.round(p * 100)}%` : "50% 35%";
  // 세로 영상은 가운데 3:4 안전 영역에, 가로 영상은 아래 자막 자리를 비워 둠
  const box = v
    ? { left: 60, right: 60, top: 280, bottom: 800 }
    : { left: 160, right: 160, top: 70, bottom: 190 };
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          ...box,
          borderRadius: 24,
          overflow: "hidden",
          boxShadow: "0 20px 60px rgba(0,0,0,0.45)",
          opacity: interpolate(f, [0, 8], [0, 1], clamp),
        }}
      >
        <Img
          src={staticFile(src)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition: pos,
            transform: `scale(${scale})`,
            transformOrigin: "50% 35%",
          }}
        />
      </div>
      {caption ? (
        // 캡처 위 왼쪽 위 라벨 (자막 자리와 겹치지 않게)
        <div
          style={{
            position: "absolute",
            left: box.left + 24,
            top: box.top + 24,
            maxWidth: width - box.left - box.right - 48,
            padding: "10px 22px",
            borderRadius: 12,
            background: "rgba(14,14,16,0.85)",
            fontSize: v ? 44 : 38,
            fontWeight: 800,
            color: THEME.fg,
            wordBreak: "keep-all",
          }}
        >
          {caption}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

const Render: React.FC<{ s: Scene }> = ({ s }) => {
  if (s.type === "text") return <TextCard text={s.text} sub={s.sub} />;
  if (s.type === "number")
    return <NumberCard value={s.value} label={s.label} />;
  if (s.type === "bar") return <BarChart title={s.title} data={s.data} />;
  if (s.type === "image")
    return <ImageCard src={s.src} caption={s.caption} motion={s.motion} />;
  return null;
};

/** 장면 표대로 배치. 음성 public/voice.wav · 자막 public/subtitles.srt (없으면 props 로 끄기) */
export const Video: React.FC<{ withAudio?: boolean; withSubtitles?: boolean }> = ({
  withAudio = false,
  withSubtitles = false,
}) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill
      style={{ background: THEME.bg, color: THEME.fg, fontFamily: THEME.font }}
    >
      {withAudio ? <Audio src={staticFile("voice.wav")} /> : null}
      {(scenes as Scene[]).map((s, i) => (
        <Sequence
          key={i}
          from={Math.round(s.start * fps)}
          durationInFrames={Math.round((s.end - s.start) * fps)}
        >
          <Render s={s} />
        </Sequence>
      ))}
      {withSubtitles ? <Subtitles /> : null}
    </AbsoluteFill>
  );
};

/** 전체 길이(프레임) = 마지막 장면 끝 */
export const totalFrames = (fps = 30) =>
  Math.round(Math.max(...(scenes as Scene[]).map((s) => s.end)) * fps);
