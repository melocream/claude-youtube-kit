# 설치 가이드

## 준비물
- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) 설치 및 로그인
- (훅 사용 시) `jq` — macOS: `brew install jq`
- (자막 사용 시) 받아쓰기 도구 — 예: `pip install openai-whisper` 또는 whisper.cpp
- (영상 렌더 시, 선택) Node.js + [Remotion](https://www.remotion.dev/) 같은 코드 기반 영상 도구

## 스킬은 어디에 두나요?
| 위치 | 쓰이는 범위 |
|---|---|
| `~/.claude/skills/스킬이름/SKILL.md` | 내 컴퓨터의 모든 프로젝트 |
| `프로젝트/.claude/skills/스킬이름/SKILL.md` | 그 프로젝트에서만 (팀과 공유할 때 좋음) |

클로드는 각 스킬의 `description` 줄을 보고 지금 쓸지 판단합니다. 스킬이 안 불려 오면 description에 "언제 쓰는지"를 더 구체적으로 적어 보세요. 직접 부르고 싶으면 `/스킬이름`처럼 입력해도 됩니다.

## CLAUDE.md는 어디에?
영상 작업 폴더 맨 위에 `CLAUDE.md`로 둡니다. 클로드 코드는 그 폴더에서 시작할 때마다 이 파일을 읽습니다.

## 훅 합치기
이미 `~/.claude/settings.json`이 있다면 `hooks/settings.example.json`의 `"hooks"` 부분만 기존 파일에 합치세요. 파일 전체를 덮어쓰면 기존 설정이 사라집니다.

동작 확인:
```bash
echo '{"tool_input":{"command":"cat .env"}}' | ~/.claude/hooks/block-secrets.sh; echo $?   # 2 가 나오면 정상(차단)
```
