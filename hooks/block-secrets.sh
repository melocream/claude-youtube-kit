#!/usr/bin/env bash
# PreToolUse(Bash) 훅: .env 같은 비밀 파일 내용을 화면에 출력하는 명령을 막습니다.
cmd=$(jq -r '.tool_input.command // ""')
if echo "$cmd" | grep -qE '(cat|less|head|tail|more|bat|grep)[^|;&]*\.env'; then
  echo "차단됨: 비밀 파일 내용을 출력하지 마세요. 키 이름만 보려면 cut -d= -f1 .env 를 쓰세요." >&2
  exit 2
fi
exit 0
