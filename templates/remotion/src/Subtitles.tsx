/**
 * 화면 아래 자막. public/subtitles.srt (tools/make_srt.py 결과)를 읽어 말하는 시간에 맞춰 띄웁니다.
 * - 가로(16:9): 화면 아래 여백 안
 * - 세로(9:16): 쇼츠·릴스 버튼과 인스타 격자(가운데 3:4)에 가리지 않는 높이
 */
import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

type Cue = { s: number; e: number; text: string };

const toSec = (t: string) => {
  const [h, m, rest] = t.trim().split(":");
  const [s, ms] = rest.split(/[,.]/);
  return +h * 3600 + +m * 60 + +s + +(ms || 0) / 1000;
};

export const parseSrt = (srt: string): Cue[] =>
  srt
    .replace(/\r/g, "")
    .split(/\n\s*\n/)
    .map((block) => {
      const lines = block.trim().split("\n");
      const i = lines.findIndex((l) => l.includes("-->"));
      if (i < 0) return null;
      const [a, b] = lines[i].split("-->");
      return {
        s: toSec(a),
        e: toSec(b),
        text: lines
          .slice(i + 1)
          .join(" ")
          .trim(),
      };
    })
    .filter((c): c is Cue => !!c && !!c.text);

export const Subtitles: React.FC<{ file?: string }> = ({
  file = "subtitles.srt",
}) => {
  const [cues, setCues] = useState<Cue[]>([]);
  const [handle] = useState(() => delayRender("자막 읽기"));
  useEffect(() => {
    fetch(staticFile(file))
      .then((r) => (r.ok ? r.text() : ""))
      .then((t) => setCues(parseSrt(t)))
      .catch(() => setCues([])) // 자막 파일이 없으면 자막 없이 렌더
      .finally(() => continueRender(handle));
  }, [file, handle]);

  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const cue = cues.find((c) => t >= c.s && t < c.e + 0.05);
  if (!cue) return null;

  const vertical = height > width;
  return (
    <AbsoluteFill
      style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: vertical ? 470 : 70,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          maxWidth: vertical ? "92%" : "80%",
          fontSize: vertical ? 56 : 52,
          fontWeight: 700,
          lineHeight: 1.35,
          textAlign: "center",
          color: "#FFFFFF",
          background: "rgba(0,0,0,0.62)",
          padding: "10px 26px",
          borderRadius: 14,
          wordBreak: "keep-all",
        }}
      >
        {cue.text}
      </div>
    </AbsoluteFill>
  );
};
