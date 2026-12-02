---
name: video-editor
description: 녹음과 대본으로 영상을 편집할 때 사용. 대본의 화면 지시(🎬)를 장면 코드로 만들고, 말하는 타이밍에 맞춰 렌더한다.
---

# 영상 편집 (코드로 편집하기)

타임라인을 마우스로 끄는 대신, **장면을 코드로 만들고 렌더**하는 방식입니다. 예시는 [Remotion](https://www.remotion.dev/)(리액트로 영상을 만드는 도구) 기준이지만, 순서는 다른 도구에서도 같습니다.

## 바로 쓰는 프로젝트

`templates/remotion/` — `npm install` 후 바로 렌더되는 Remotion 프로젝트. 장면 4종(텍스트 카드·숫자 카드·막대 차트·이미지 캡처) + 화면 아래 자막 + 16:9(`Main`)·9:16(`Vertical`).
장면 종류를 늘릴 때는 `src/Scenes.tsx`에 컴포넌트를 추가하고 `tools/make_scenes.py`의 장면 판별에 한 줄 더한다.

## 입력

- `대본.md` (🎙 대사 + 🎬 화면 지시 — 🎬 줄 하나 = 장면 하나)
- 녹음 파일

## 순서 (키트 경로를 `$K`라고 할 때)

1. **받아쓰기**: `python $K/tools/transcribe.py 녹음.mp3 --raw`
2. **다시 말한 곳**: `python $K/tools/find_retakes.py 녹음.mp3 녹음.words.json --deep` → 제안을 사람에게 보여 주고 확인받는다
3. **컷·쉼·음량**: `python $K/tools/cut_audio.py 녹음.mp3 녹음.words.json --cuts 녹음.cuts.json` → `narration.wav` (-14 LUFS)
4. **다시 받아쓰기**: `python $K/tools/transcribe.py narration.wav --script 대본.md`
5. **자막**: `python $K/tools/make_srt.py narration.words.json` → `narration.srt` (고유명사 오타는 `--fix`)
6. **장면 표**: `python $K/tools/make_scenes.py 대본.md narration.words.json --out scenes.json` → 출력된 장면 목록을 보고 종류·문구를 확인. "⚠️ 이미지 없음"이 나오면 사람에게 파일을 받거나 텍스트 카드로 둔다
7. **프로젝트 준비**: `cp -R $K/templates/remotion my-video && cd my-video && npm install`, 그리고 `narration.wav → public/voice.wav`, `narration.srt → public/subtitles.srt`, `scenes.json → src/scenes.json`, 이미지 장면에 쓰는 캡처 파일 → `public/`
8. **미리보기**: 장면마다 시작 프레임을 `npx remotion still Main out/s1.png --frame=<시작초×30+10>`으로 뽑아 직접 열어 보고 겹침·잘림·오타를 고친다
9. **렌더**: `npm run render` (16:9) / `npm run render:vertical` (9:16)
10. **최종 확인**: 길이·음량을 확인하고, 사람에게 완성본을 처음부터 끝까지 보게 한다

## 규칙

- 화면 하나가 6~8초 넘게 그대로 있지 않게 한다 (움직임·전환 추가)
- 숫자는 대본·출처와 같은지 렌더 전에 한 번 더 대조한다
- 남의 영상·이미지는 사용 조건을 확인하고 출처를 표기한다
- 렌더가 끝나면 중간 파일(미리보기 이미지, 임시 렌더)은 정리하고 완성본만 남긴다
- 완성본은 사람이 처음부터 끝까지 한 번 본 뒤 업로드한다
- **숫자는 말하는 순간 바로** 뜬다 (단어 타임스탬프의 그 단어 시작 프레임). 늦게 뜨면 놓친다
- **글보다 차트**: 비교는 막대, 추세는 선, 핵심 한 개는 숫자 카드. 글만 있는 화면은 최소로
- 리액션 컷(짧은 밈)은 1분에 한 번 정도, 1~2초
- 얼굴 촬영본을 같이 쓸 때: 박수 소리로 음성과 영상을 맞추고(파형 상호상관), 음성에서 자른 구간을 영상에도 똑같이 적용한다 (`narration.edit.json` 매핑)
- 세로(1080×1920) 릴스는 인스타 프로필 격자에서 가운데 3:4(위아래 약 240px 잘림)만 보인다. 글·얼굴은 그 안에

## 자주 하는 실수
- 장면마다 새 컴포넌트를 만듦 → 느리고 품질이 들쭉날쭉. 종류를 5~6개로 고정해 재사용
- 문장 시작이 아니라 대본 순서로 시간을 나눔 → 말과 화면이 어긋남 (make_scenes.py가 단어 시간으로 맞춤)
- 잘린 음성이 아니라 원본 녹음의 words.json으로 장면·자막을 만듦 → 컷 이후 시간이 전부 밀림
- 미리보기 없이 전체 렌더 → 잘린 글자를 렌더 후에야 발견
- 음량 정규화를 빠뜨려 다른 영상보다 소리가 작음

## 마지막 확인
- [ ] 장면 시작 프레임 이미지를 모두 봤고 겹침·잘림·오타가 없다
- [ ] 화면의 숫자가 대본·출처와 같다
- [ ] 6~8초 넘게 멈춘 화면이 없다
- [ ] 음량 −14 LUFS 근처, 끝까지 소리가 맞다
