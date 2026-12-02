# 편집 가이드 — 코드로 영상 편집하기

클로드 코드는 편집 프로그램의 타임라인을 직접 끌지는 못합니다. 대신 **영상을 코드로 만드는 도구**([Remotion](https://www.remotion.dev/))를 쓰면, 대본과 녹음만으로 편집을 맡길 수 있습니다. 이 키트에는 바로 렌더되는 프로젝트(`templates/remotion/`)와 장면 표를 자동으로 만드는 도구가 들어 있습니다.

## 전체 흐름 (명령 7줄)

```
녹음.mp3 ─▶ 받아쓰기 ─▶ 다시 말한 곳 찾기 ─▶ 자르기·쉼 줄이기·음량 ─▶ narration.wav
narration.wav ─▶ 다시 받아쓰기 ─▶ 자막(.srt) + 장면 표(scenes.json, 대본의 🎬 줄로) ─▶ 렌더 ─▶ 완성본
```

```bash
K=~/claude-youtube-kit            # 키트를 받은 위치

python $K/tools/transcribe.py 녹음.mp3 --raw                                  # 1. 단어 시간 (더듬음까지)
python $K/tools/find_retakes.py 녹음.mp3 녹음.words.json --deep              # 2. 다시 말한 곳 → 녹음.cuts.json (확인!)
python $K/tools/cut_audio.py 녹음.mp3 녹음.words.json --cuts 녹음.cuts.json  # 3. → narration.wav (-14 LUFS)
python $K/tools/transcribe.py narration.wav --script 대본.md                 # 4. 편집된 음성 다시 받아쓰기
python $K/tools/make_srt.py narration.words.json                             # 5. → narration.srt
python $K/tools/make_scenes.py 대본.md narration.words.json --out scenes.json # 6. → scenes.json (캡처 이미지는 대본과 같은 폴더에)

cp -R $K/templates/remotion my-video && cd my-video && npm install            # 7. 렌더
cp ../narration.wav public/voice.wav && cp ../narration.srt public/subtitles.srt && cp ../scenes.json src/
cp ../*.png ../*.jpg public/ 2>/dev/null   # 이미지 장면에 쓸 캡처가 있으면
npm run still            # 한 프레임 확인 (out/check.png)
npm run render           # 16:9 → out/video.mp4
npm run render:vertical  # 9:16 → out/vertical.mp4
```

음량은 3번에서 이미 -14 LUFS로 맞춰지므로 렌더 결과를 그대로 올려도 됩니다.

## 대본 쓰는 법 (장면 자동 생성용)

`make_scenes.py`는 🎬 줄 하나를 장면 하나로 만들고, 그 아래 🎙 문장이 들리는 순간을 장면 시작으로 잡습니다.

```
🎬 텍스트 카드: "AI 요금, 진짜 얼마일까?"
001 🎙 같은 질문을 AI 세 곳에 똑같이 천 번 물어봤습니다.
🎬 숫자 카드: "11배" 가장 싼 곳 vs 비싼 곳
002 🎙 가장 싼 곳과 비싼 곳, 비용이 11배 차이 났어요.
🎬 막대 차트: 질문 1,000개 비용 A 1.7 · B 7.6 · C 19.1 (달러)
003 🎙 A는 2달러가 안 됐고, C는 19달러가 넘었습니다.
🎬 화면 캡처: pricing.png "요금표 화면" (스크롤)
004 🎙 그런데 답의 품질 차이는 그만큼 크지 않았어요.
```

| 🎬 문구                                      | 장면                                           |
| -------------------------------------------- | ---------------------------------------------- |
| "숫자" 포함, 또는 따옴표 안이 숫자로 시작    | 숫자 카드 (따옴표 안 = 큰 숫자, 나머지 = 설명) |
| "막대"/"차트" + `이름 값 · 이름 값` 2개 이상 | 막대 차트 (끝의 `(단위)`는 제목에)             |
| "캡처"/"화면"/"이미지"/"사진" + 파일 이름     | 이미지 장면 (천천히 확대, "스크롤"이면 위→아래로 훑기, 따옴표 안 = 라벨). 파일이 없으면 텍스트 카드 + 경고 |
| 그 외                                        | 텍스트 카드 (따옴표 안 문구)                   |

🎬 없이 🎙만 있으면 문장마다 텍스트 카드가 됩니다. 자동으로 만든 `scenes.json`은 손으로(또는 클로드 코드에게 말해서) 고쳐도 됩니다.

## 장면 종류 늘리기

기본 장면은 4종입니다: 텍스트 카드 · 숫자 카드 · 막대 차트 · 이미지(캡처). 더 필요하면 `templates/remotion/src/Scenes.tsx`에 컴포넌트를 추가하고 `Render`에 한 줄 연결하세요. 클로드 코드에게는 이렇게 부탁하면 됩니다.

```
Scenes.tsx에 "reaction" 장면을 추가해 줘. public/의 짧은 이미지·GIF를 1~2초 띄우고, 대본에서 🎬 리액션: 파일명.gif 이면 이 장면이 되게 make_scenes.py도 고쳐 줘
```

남이 만든 화면·이미지는 사용 조건을 확인하고 출처를 표기하세요.

## 미리보기 확인

```bash
npx remotion still Main out/check_300.png --frame=300      # 300번째 프레임
npx remotion still Vertical out/check_v.png --frame=300    # 세로
```

클로드 코드에게 "장면마다 시작 프레임 이미지 뽑아서 겹치거나 잘린 곳 있는지 봐 줘"라고 하면, 이미지를 직접 열어 보고 고칩니다.

## 세로 영상(쇼츠·릴스)

`Vertical`(1080×1920)은 같은 장면을 세로 배치로 그립니다. 자막은 쇼츠 버튼과 인스타 프로필 격자(가운데 3:4)에 가리지 않는 높이에 놓입니다. 롱폼의 한 꼭지를 쇼츠로 만들 때는 그 구간의 음성·자막·장면만 잘라서 렌더하세요.

## 얼굴 촬영본을 같이 쓸 때

음성에서 자른 구간을 영상에도 똑같이 적용해야 합니다. `cut_audio.py`가 만드는 `narration.edit.json`(원본 시간 → 편집 시간)을 쓰세요.

## 잘 되는 요령

- **장면 종류를 5~6개로 고정**하고 계속 재사용하세요. 영상마다 새로 만들면 느려지고 품질이 들쭉날쭉해집니다.
- **숫자는 말하는 순간 바로** 띄우세요. 장면 표의 시작이 단어 타임스탬프에서 오는 이유입니다.
- **6~8초마다 화면 변화**를 주세요. 한 장면이 길면 🎬 줄을 하나 더 넣으면 됩니다.
- **처음 한 편은 같이 만들면서** "이 장면은 이렇게" 규칙을 `video-editor/SKILL.md`에 쌓아 두세요.
