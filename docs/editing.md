# 편집 가이드 — 코드로 영상 편집하기

클로드 코드는 편집 프로그램의 타임라인을 직접 끌지는 못합니다. 대신 **영상을 코드로 만들 수 있는 도구**를 쓰면, 대본과 녹음만으로 편집을 맡길 수 있습니다. 이 가이드는 [Remotion](https://www.remotion.dev/) 기준입니다.

## 전체 흐름

```
녹음.mp3 ─▶ 받아쓰기(단어 타임스탬프) ─▶ 컷 목록 ─▶ 잘린 음성
대본.md (🎬 화면 지시) ─────────────────────────────▶ 장면 표 ─▶ 장면 코드 ─▶ 렌더 ─▶ 음량 정규화 ─▶ 완성본
```

## 1. 프로젝트 만들기

```bash
npx create-video@latest my-channel-video
cd my-channel-video
npm run dev        # 브라우저에서 미리보기 (Remotion Studio)
```

> 바로 돌려 볼 수 있는 코드: [`templates/remotion/`](../templates/remotion/) (장면 3종 + scenes.json). 아래 예시 화면이 이 템플릿으로 렌더한 결과입니다.
>
> ![장면 예시](images/scenes_example.png)

## 2. 장면 표

클로드 코드에게 이렇게 부탁하세요.

```
대본.md랑 words.json(단어 타임스탬프)을 보고,
문장마다 시작·끝 시간, 장면 종류(숫자 카드/차트/자료 화면/텍스트 카드/리액션), 내용을 scenes.json으로 만들어 줘
```

예시:

```json
[
  {
    "start": 0.0,
    "end": 4.2,
    "type": "text",
    "text": "AI 요금, 진짜 얼마일까?"
  },
  {
    "start": 4.2,
    "end": 9.8,
    "type": "number",
    "value": "11배",
    "label": "같은 문제, 비용 차이"
  },
  {
    "start": 9.8,
    "end": 16.0,
    "type": "bar",
    "data": [
      ["A", 1.7],
      ["B", 7.6],
      ["C", 19.1]
    ]
  }
]
```

## 3. 장면 컴포넌트 (최소 예시)

```tsx
// src/NumberCard.tsx — 숫자가 말하는 순간 바로 뜨는 카드
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export const NumberCard: React.FC<{ value: string; label: string }> = ({
  value,
  label,
}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, 6], [0.8, 1], {
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill
      style={{
        background: "#111",
        color: "#fff",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <div
        style={{ fontSize: 200, fontWeight: 800, transform: `scale(${scale})` }}
      >
        {value}
      </div>
      <div style={{ fontSize: 56, opacity: 0.8 }}>{label}</div>
    </AbsoluteFill>
  );
};
```

```tsx
// src/Video.tsx — 장면 표대로 배치 + 음성
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useVideoConfig,
} from "remotion";
import scenes from "./scenes.json";
import { NumberCard } from "./NumberCard";

export const Video: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill>
      <Audio src={staticFile("voice.mp3")} />
      {scenes.map((s, i) => (
        <Sequence
          key={i}
          from={Math.round(s.start * fps)}
          durationInFrames={Math.round((s.end - s.start) * fps)}
        >
          {s.type === "number" ? (
            <NumberCard value={s.value!} label={s.label!} />
          ) : null}
          {/* text / bar / page / meme 컴포넌트도 같은 방식으로 추가 */}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
```

`src/Root.tsx`에서 `<Composition id="Main" component={Video} fps={30} width={1920} height={1080} durationInFrames={...} />`로 등록합니다.

## 4. 미리보기 프레임 확인

```bash
# 특정 프레임을 이미지로 뽑아 확인 (예: 300번째 프레임)
npx remotion still Main out/check_300.png --frame=300
```

클로드 코드에게 "장면마다 시작 프레임 이미지 뽑아서 겹치거나 잘린 곳 있는지 봐 줘"라고 하면, 이미지를 직접 열어 보고 고칩니다.

## 5. 렌더와 음량

```bash
npx remotion render Main out/final_raw.mp4
# 유튜브 권장 음량 근처(-14 LUFS)로 맞추기
ffmpeg -i out/final_raw.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy out/final.mp4
```

## 6. 세로 영상(쇼츠·릴스)

같은 장면 컴포넌트를 `width={1080} height={1920}`인 Composition에 다시 배치하면 됩니다. 롱폼의 한 꼭지(30~60초)를 잘라 쇼츠로 만들 때는 장면 표에서 그 구간만 가져오세요.

## 잘 되는 요령

- **장면 종류를 5~6개로 고정**하고 계속 재사용하세요. 영상마다 새로 만들면 느려지고 품질이 들쭉날쭉해집니다.
- **숫자는 말하는 순간 바로** 띄우세요. 늦게 뜨면 시청자가 놓칩니다.
- **6~8초마다 화면 변화**를 주세요 (확대, 스크롤, 다음 장면).
- **처음 한 편은 같이 만들면서** "이 장면은 이렇게" 규칙을 `video-editor/SKILL.md`에 쌓아 두세요.
