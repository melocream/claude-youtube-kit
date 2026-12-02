# Remotion 영상 프로젝트 (바로 렌더)

음성(`public/voice.wav`) + 자막(`public/subtitles.srt`) + 장면 표(`src/scenes.json`)만 넣으면 영상이 나오는 프로젝트입니다. 장면 4종 **텍스트 카드 · 숫자 카드 · 막대 차트 · 이미지(캡처를 천천히 확대하거나 위→아래로 훑기)**와 화면 아래 자막이 들어 있습니다. 이미지 장면 파일은 `public/`에 넣습니다 (예시: `public/sample_capture.png`).

![예시](../../docs/images/scenes_example.png)

## 쓰는 법

```bash
cp -R claude-youtube-kit/templates/remotion my-video
cd my-video && npm install

# tools/ 로 만든 결과물 넣기 (docs/editing.md 의 1~6번)
cp ../narration.wav public/voice.wav
cp ../narration.srt public/subtitles.srt
cp ../scenes.json src/scenes.json

npm run still            # 한 프레임 확인 → out/check.png
npm run render           # 16:9 롱폼 → out/video.mp4
npm run render:vertical  # 9:16 쇼츠·릴스 → out/vertical.mp4
npm run studio           # 브라우저에서 미리보기·수정
```

음성·자막 없이 장면만 확인하려면 `npm run demo` (out/demo.png).

## 파일

| 파일                | 역할                                                                          |
| ------------------- | ----------------------------------------------------------------------------- |
| `src/Scenes.tsx`    | 장면 컴포넌트 + 장면 표대로 배치. 색·글꼴은 맨 위 `THEME`                     |
| `src/Subtitles.tsx` | `public/subtitles.srt`를 읽어 말하는 시간에 자막 표시 (세로는 안전 영역 높이) |
| `src/scenes.json`   | 장면 표. `tools/make_scenes.py`가 대본·받아쓰기로 만들어 줌                   |
| `src/Root.tsx`      | `Main`(1920×1080) · `Vertical`(1080×1920). 길이 = 마지막 장면 끝              |

필요: Node.js 18+, ffmpeg(도구 쪽). Remotion은 개인·소규모 팀 무료이고, 회사 규모에 따라 라이선스가 필요할 수 있습니다([remotion.dev/license](https://www.remotion.dev/license)).
