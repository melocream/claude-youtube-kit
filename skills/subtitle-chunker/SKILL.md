---
name: subtitle-chunker
description: 녹음 파일을 받아쓰고 자막을 만들거나, 더듬은 구간을 찾아 자를 때 사용.
---

# 받아쓰기 · 자막

키트의 `tools/` 스크립트를 씁니다. 필요: `ffmpeg`, `pip install -r tools/requirements.txt`
(맥 Apple Silicon은 `pip install mlx-whisper numpy`가 더 빠릅니다)

## 순서

1. **받아쓰기 (더듬음까지)**
   `python tools/transcribe.py 녹음.mp3 --raw` → `녹음.words.json`
2. **다시 말한 곳 찾기**
   `python tools/find_retakes.py 녹음.mp3 녹음.words.json --deep` → `녹음.cuts.json`
   - 같은 말을 두 번 했으면 **뒤의 것을 남긴다**
   - 받아쓰기는 반복을 한 번으로 합쳐 적는 일이 많아서, `--deep`이 구간마다 다시 받아써서 확인한다
   - 결과는 제안이다. "확인 필요" 구간은 소리 크기(무음)를 보고 자를 경계를 정한 뒤 사용자에게 보여 준다
3. **자르기 + 쉼 줄이기 + 음량 맞추기**
   `python tools/cut_audio.py 녹음.mp3 녹음.words.json --cuts 녹음.cuts.json --out narration.wav`
   - `narration.edit.json`(원본→편집 시간 매핑)이 함께 나온다. 영상도 같은 구간으로 자를 때 쓴다
4. **편집된 음성 다시 받아쓰기** (대본 힌트로 고유명사 정확도↑)
   `python tools/transcribe.py narration.wav --script 대본.md`
5. **문장 단위 자막**
   `python tools/make_srt.py narration.words.json --fix fix.json --max 22` → `narration.srt`
   - `fix.json`: 고유명사 표기 사전. 예 `{"기톱": "깃허브", "클로드코드": "클로드 코드"}`

## 규칙

- 자막은 말한 그대로 쓴다. 뜻을 바꾸는 수정은 하지 않는다 (표기 통일만)
- 한두 단어짜리 꼬리는 앞 줄에 붙인다 (make_srt가 자동으로 함)
- 자른 구간 목록(시작·끝·이유)을 사용자에게 보여 주고 확인받는다
- 편집본을 다시 받아써서 반복이 남지 않았는지 마지막으로 확인한다

## 자주 하는 실수
- 대본 힌트를 넣고 받아쓴 결과로 반복을 찾음 → 힌트가 더듬음을 지운다. 반복 찾기는 `--raw`로
- 받아쓰기 시간 그대로 자름 → 경계가 어긋나 말이 잘림. 무음 경계에 맞춘다 (find_retakes가 자동으로 맞춤)
- 앞에 말한 것을 남김 → 보통 뒤가 더 매끄럽다
- 고유명사 사전 없이 자막을 나눔 → "기톱"처럼 틀린 표기가 그대로 남음. 사전을 먼저 적용하고 나눈다

## 마지막 확인
- [ ] 자른 구간을 사용자에게 보여 주고 확인받았다
- [ ] 편집본을 다시 받아써서 반복이 없다
- [ ] 자막에 한두 단어 꼬리 줄이 없다
- [ ] 제품·인명 표기가 맞다

예시 결과: `examples/words.sample.json`, `examples/cuts.sample.json`, `examples/sample.srt`
