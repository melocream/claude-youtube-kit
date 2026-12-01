/**
 * 장면 컴포넌트 3종 + 장면 표(scenes.json)대로 배치하는 Video.
 * 사용: `npx create-video@latest` 로 만든 프로젝트의 src/ 에 이 파일과 scenes.json 을 복사하고,
 *       Root.tsx 에 <Composition id="Main" component={Video} ... /> 를 등록하세요 (README 참고).
 * 색·글꼴은 맨 위 THEME 만 바꾸면 전체에 적용됩니다.
 */
import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import scenes from "./scenes.json";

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
    };

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 소제목·질문 카드: 아래에서 살짝 올라오며 등장 */
export const TextCard: React.FC<{ text: string; sub?: string }> = ({
  text,
  sub,
}) => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, 8], [30, 0], clamp);
  return (
    <AbsoluteFill
      style={{ justifyContent: "center", alignItems: "center", padding: 120 }}
    >
      <div
        style={{
          transform: `translateY(${y}px)`,
          opacity: interpolate(f, [0, 6], [0, 1], clamp),
          textAlign: "center",
        }}
      >
        <div style={{ fontSize: 110, fontWeight: 800, lineHeight: 1.2 }}>
          {text}
        </div>
        {sub ? (
          <div style={{ fontSize: 48, color: THEME.mute, marginTop: 30 }}>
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
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          fontSize: 260,
          fontWeight: 900,
          color: THEME.accent,
          transform: `scale(${0.7 + 0.3 * s})`,
        }}
      >
        {value}
      </div>
      <div style={{ fontSize: 56, color: THEME.mute }}>{label}</div>
    </AbsoluteFill>
  );
};

/** 막대 차트: 막대가 차례로 자라고, 값은 바로 표시 */
export const BarChart: React.FC<{
  title: string;
  data: [string, number][];
}> = ({ title, data }) => {
  const f = useCurrentFrame();
  const max = Math.max(...data.map((d) => d[1]));
  return (
    <AbsoluteFill style={{ padding: "110px 160px" }}>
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
            <div style={{ width: 120, fontSize: 54, fontWeight: 700 }}>{k}</div>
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

const Render: React.FC<{ s: Scene }> = ({ s }) => {
  if (s.type === "text") return <TextCard text={s.text} sub={s.sub} />;
  if (s.type === "number")
    return <NumberCard value={s.value} label={s.label} />;
  if (s.type === "bar") return <BarChart title={s.title} data={s.data} />;
  return null;
};

/** 장면 표대로 배치. 음성 파일이 있으면 public/voice.wav 에 두고 withAudio 를 true 로 */
export const Video: React.FC<{ withAudio?: boolean }> = ({
  withAudio = false,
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
    </AbsoluteFill>
  );
};

/** 전체 길이(프레임) = 마지막 장면 끝 */
export const totalFrames = (fps = 30) =>
  Math.round(Math.max(...(scenes as Scene[]).map((s) => s.end)) * fps);
