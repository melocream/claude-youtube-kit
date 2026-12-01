# Remotion 장면 템플릿

장면 표(`scenes.json`)만 바꾸면 영상이 나오는 최소 템플릿입니다. 장면 3종: **텍스트 카드 · 숫자 카드 · 막대 차트**.

![예시](../../docs/images/scenes_example.png)

## 쓰는 법

```bash
npx create-video@latest my-video     # Blank 템플릿 선택
cd my-video
cp ../claude-youtube-kit/templates/remotion/Scenes.tsx ../claude-youtube-kit/templates/remotion/scenes.json src/
```

`src/Root.tsx`:

```tsx
import { Composition } from "remotion";
import { Video, totalFrames } from "./Scenes";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Main"
      component={Video}
      fps={30}
      width={1920}
      height={1080}
      durationInFrames={totalFrames(30)}
    />
    <Composition
      id="Vertical"
      component={Video}
      fps={30}
      width={1080}
      height={1920}
      durationInFrames={totalFrames(30)}
    />
  </>
);
```

```bash
npx remotion still Main out/check.png --frame=140   # 한 프레임 확인
npx remotion render Main out/final.mp4               # 렌더
```

음성을 넣으려면 `public/voice.wav`에 두고 `defaultProps={{ withAudio: true }}`를 Composition에 추가하세요.
색·글꼴은 `Scenes.tsx` 맨 위 `THEME`만 바꾸면 됩니다.

## 장면 표 만들기

클로드 코드에게:

```
대본.md의 🎬 줄과 narration.words.json을 보고 scenes.json을 만들어 줘.
문장 첫 단어 시간이 start, 다음 장면 시작이 end. 종류는 text/number/bar 중에서.
```
