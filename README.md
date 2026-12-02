# 🎬 Claude Code YouTube Kit — 클로드 코드로 유튜브 채널 운영하기

> 대본 → 녹음 → 자막 → 썸네일 → 업로드 → 성과 점검까지, 유튜브 채널 운영의 반복 작업을 **클로드 코드**에게 맡기는 세팅 키트입니다.
> 복사해서 내 채널 정보만 채우면 바로 쓸 수 있는 **CLAUDE.md 템플릿 · 스킬 8개 · 안전 훅 2개**, 그리고 바로 돌아가는 **받아쓰기·컷·자막·장면 표 도구 5개 · 바로 렌더되는 Remotion 프로젝트(자막 포함) · 실제 예시 결과물**이 들어 있습니다.

![템플릿으로 렌더한 장면 예시](docs/images/scenes_example.png)

## 🚀 가장 쉬운 시작 — 클로드 코드에 이 한 줄만

영상 폴더(녹음 파일·대본이 있는 곳)에서 `claude`를 실행하고 아래를 그대로 붙여 넣으세요. 설치부터 편집까지 알아서 진행합니다.

```
https://github.com/melocream/claude-youtube-kit 이 키트를 설치해 주고, 이 키트 방식대로 이 폴더의 녹음 파일과 대본으로 영상을 편집해 줘.
```

- 대본이 아직 없다면: `… 설치해 주고, [주제]로 3분짜리 대본부터 써 줘.`
- 클로드 코드가 자를 곳·자막·장면을 보여 주면 확인만 하면 됩니다. 결과는 16:9 `out/video.mp4`, 쇼츠·릴스용 9:16 `out/vertical.mp4` (자막 포함). 공개 글(제목·설명)은 올리기 전에 꼭 먼저 보여 줍니다.

**English summary** — A starter kit for running a YouTube channel with Claude Code: a `CLAUDE.md` template, 8 skills (script, subtitles, video editing with Remotion, thumbnail brief, description, upload checklist, analytics review, trend scout), 2 safety hooks, working Python tools (transcribe with word timestamps, find retakes, cut & loudness-normalize, sentence-level SRT), a Remotion scene template and real example outputs. Korean-first; copy, fill in your channel details, and go.

---

## 🗺️ 한눈에 보기

```
1. 소재 찾기    trend-scout
2. 대본         script-writer
3. 녹음·촬영    🎙 사람이 직접
4. 자막·컷      subtitle-chunker
5. 편집·렌더    video-editor
6. 썸네일       thumbnail-brief
7. 설명란       description-writer
8. 업로드       upload-checklist   (공개 글은 사람이 승인)
9. 성과 점검    analytics-review   → 다음 소재로
```

사람이 하는 일은 **주제 고르기, 녹음·촬영, 공개 전 확인** 세 가지입니다. 나머지는 클로드 코드가 초안을 만들고, 사람이 승인합니다.

## 📦 들어 있는 것

| 폴더                        | 내용                                                         |
| --------------------------- | ------------------------------------------------------------ |
| `CLAUDE.md.template`        | 채널 정보, 폴더 구조, 공개 전 확인, 숫자·비밀 정보 규칙      |
| `skills/script-writer`      | 녹음용 대본 (🎙 대사 + 🎬 화면 지시 + 팩트 체크 표)           |
| `skills/description-writer` | 설명란·목차·태그·고정 댓글                                   |
| `skills/thumbnail-brief`    | 질문형 헤드라인 3개 + 칩 + 그래픽, 최근 썸네일과 다른 팔레트 |
| `skills/subtitle-chunker`   | 받아쓰기, 다시 말한 문장 컷, 문장 단위 자막                  |
| `skills/video-editor` | 대본의 🎬 화면 지시 → 장면 표 → 장면 코드(Remotion) → 렌더 → 음량 맞추기 |
| `skills/upload-checklist`   | 계정 확인 · 승인 · 중복 방지 체크리스트                      |
| `skills/analytics-review`   | 같은 유형끼리 비교하고 다음 행동 1~3개                       |
| `skills/trend-scout`        | 최근 7일 인기 영상 → 내 채널 각도 한 줄                      |
| `hooks/`                    | 위험 명령 차단, 비밀 파일 출력 차단                          |
| `tools/`                    | **바로 돌아가는 도구 5개**: 받아쓰기(단어 시간) · 다시 말한 곳 찾기 · 컷+쉼 줄이기+음량 · 문장 단위 자막(.srt) · 대본→장면 표(scenes.json) |
| `templates/remotion/`       | `npm install` 후 바로 렌더되는 프로젝트: 장면 4종(텍스트·숫자·막대·이미지 캡처) + 자막 + 16:9·9:16 |
| `examples/`                 | 대본·단어 시간·컷 제안·자막·설명란 예시 (실제 녹음으로 만든 결과 포함) |
| `docs/`                     | 설치 가이드, **편집 가이드(코드로 편집하기)**, 작업 흐름, 안전 원칙, 추천 MCP |

## ⚡ 5분 설치

```bash
# 1. 받기
git clone https://github.com/melocream/claude-youtube-kit.git
cd claude-youtube-kit

# 2. 스킬 복사 (모든 프로젝트에서 쓰기)
mkdir -p ~/.claude/skills
cp -R skills/* ~/.claude/skills/

# 3. 영상 프로젝트 폴더에 규칙 파일 넣기
cp CLAUDE.md.template ~/내영상폴더/CLAUDE.md   # 열어서 [ ] 부분 채우기

# 4. (선택) 안전 훅
mkdir -p ~/.claude/hooks
cp hooks/*.sh ~/.claude/hooks/ && chmod +x ~/.claude/hooks/*.sh
# hooks/settings.example.json 내용을 ~/.claude/settings.json 의 "hooks"에 합치기 (jq 필요)

# 5. 받아쓰기·자막·편집 도구 — ffmpeg, Node.js 18+ 필요
pip install -r tools/requirements.txt      # 맥(Apple Silicon)은: pip install mlx-whisper numpy
```

설치 후 영상 폴더에서 `claude`를 실행하고 이렇게 말해 보세요.

```
이 주제로 8분짜리 대본 써 줘: [주제]
녹음 파일 넣었어. 받아쓰고 다시 말한 곳 표시해 줘
설명란이랑 썸네일 문구 후보 보여 줘
```

자세한 내용은 [docs/setup.md](docs/setup.md), 편집 방식은 [docs/editing.md](docs/editing.md)를 보세요.

## 🧰 녹음 → 완성 영상 (명령 7줄)

```bash
python tools/transcribe.py 녹음.mp3 --raw                                   # 단어별 시간 (더듬음까지)
python tools/find_retakes.py 녹음.mp3 녹음.words.json --deep               # 다시 말한 곳 → 자르기 제안
python tools/cut_audio.py 녹음.mp3 녹음.words.json --cuts 녹음.cuts.json   # 자르고, 쉼 줄이고, -14 LUFS
python tools/transcribe.py narration.wav --script 대본.md && python tools/make_srt.py narration.words.json
python tools/make_scenes.py 대본.md narration.words.json --out scenes.json # 대본의 🎬 줄 → 장면 표 (캡처 이미지는 대본 옆에)
cp -R templates/remotion my-video && cd my-video && npm install            # 음성·자막·장면 표를 넣고
npm run render && npm run render:vertical                                   # 16:9 + 9:16 렌더
```

```
자르기 제안    3.81–   7.85  '가장 싼 곳과 비싼 곳, 비용이 11배 차이' 를 연달아 두 번 말함 → 뒤의 것을 남김
원본 29.1초 → 편집 24.7초 (자른 구간 1개) → narration.wav
자막 11줄 → narration.srt
장면 4개 {'text': 2, 'number': 1, 'bar': 1} · 길이 24.94초 → scenes.json
```

예시 대본(`examples/대본_예시.md`)으로 실제로 돌린 결과입니다. 자세한 순서와 대본 쓰는 법은 [docs/editing.md](docs/editing.md). 클로드 코드에게는 "녹음 넣었어, 이 키트 방식대로 편집해 줘"라고만 하면 subtitle-chunker → video-editor 스킬이 이 순서대로 실행합니다.

## 🛡️ 이 키트의 원칙

1. **공개되는 글은 사람이 먼저 본다** — 제목·설명·댓글·캡션은 승인 후에만 올립니다
2. **올리기 직전 계정을 확인한다** — 채널이 여러 개라면 가장 흔한 사고입니다
3. **실패하면 다시 누르지 말고 먼저 확인한다** — 중복 업로드·중복 댓글 방지
4. **숫자는 출처와 함께** — 확인 못 한 건 [확인 필요]
5. **비밀 키는 화면에 안 띄운다** — 훅으로 막아 둡니다

[docs/safety.md](docs/safety.md)에 이유와 사례를 정리했습니다.

## ✏️ 내 채널에 맞게 고치기

스킬은 그냥 마크다운 파일입니다. 결과가 마음에 안 들면 **규칙을 한 줄 추가**하세요. 예를 들어 썸네일이 매번 비슷하다면 `thumbnail-brief/SKILL.md`의 규칙에 "배경은 사진 말고 단색" 같은 줄을 넣으면 됩니다. 이렇게 쌓인 규칙이 곧 내 채널의 매뉴얼이 됩니다.

## 🤝 기여

내 채널에서 잘 쓰는 스킬이 있다면 PR로 보내 주세요. `skills/스킬이름/SKILL.md` 하나면 됩니다.

## 📚 함께 보면 좋은 자료

- [awesome-ml-study](https://github.com/melocream/awesome-ml-study) — 머신러닝·딥러닝 공부 자료 (난이도별)
- [awesome-llm-study](https://github.com/melocream/awesome-llm-study) — LLM·에이전트 공부 자료 모음

---

## 데이터가 답이다 더 보기

- 📺 유튜브 · 데이터가 답이다 — https://www.youtube.com/@데이터가답이다
- 📊 네이버 프리미엄콘텐츠 · 데이터가 답이다 연구소 — https://contents.premium.naver.com/answerindata/answerindatalab
- 🤖 마블로 베타 신청 (AI 에이전트 팀 관제 플랫폼) — https://marblo.app/founders
- 📢 공개 텔레그램 채널 — https://t.me/AnswerInData

MIT License
