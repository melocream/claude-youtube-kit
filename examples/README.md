# 예시 결과물

스킬과 도구가 실제로 만드는 파일입니다. `words`·`cuts`·`srt`는 **실제 릴스 녹음**을 도구에 넣어 나온 결과 그대로입니다.

| 파일                | 만드는 것                                              | 설명                                                             |
| ------------------- | ------------------------------------------------------ | ---------------------------------------------------------------- |
| `대본_예시.md`      | script-writer 스킬                                     | 🎙 대사 + 🎬 화면 지시 + 팩트 체크 표 (숫자는 [예시])             |
| `words.sample.json` | `tools/transcribe.py --raw`                            | 단어별 시작·끝 시간. "어떤 순서로 보면 되는지"를 두 번 말한 구간 |
| `cuts.sample.json`  | `tools/find_retakes.py`                                | 위 구간에서 **앞의 것을 자르자**는 제안 (쉼 경계에 맞춤)         |
| `sample.srt`        | `tools/cut_audio.py` → `transcribe.py` → `make_srt.py` | 자른 음성으로 만든 문장 단위 자막                                |
| `설명란_예시.md`    | description-writer 스킬                                | 설명란 · 목차 · 태그 · 고정 댓글                                 |

흐름:

```
녹음.mp3 ─ transcribe --raw ─▶ words.json ─ find_retakes ─▶ cuts.json (사람이 확인)
        └──────────── cut_audio ──────────▶ narration.wav ─ transcribe ─ make_srt ─▶ .srt
```
