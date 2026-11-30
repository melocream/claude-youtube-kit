#!/usr/bin/env bash
# PreToolUse(Bash) 훅: 되돌리기 어려운 명령을 막습니다.
# 종료 코드 2 = 실행 차단. stderr 내용이 클로드에게 전달됩니다.
cmd=$(jq -r '.tool_input.command // ""')
if echo "$cmd" | grep -qE 'rm -rf|git push (-f|--force)|git reset --hard|DROP TABLE'; then
  echo "차단됨: 되돌리기 어려운 명령입니다. 사용자에게 먼저 확인받으세요." >&2
  exit 2
fi
exit 0
