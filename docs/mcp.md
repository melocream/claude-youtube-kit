# 함께 쓰면 좋은 도구 (MCP)

MCP는 클로드 코드에 외부 도구를 연결하는 방법입니다. 유튜브 운영에 쓸 만한 것들:

| 용도 | 예시 | 메모 |
|---|---|---|
| 브라우저 조작 (업로드·댓글·스튜디오) | [Playwright MCP](https://github.com/microsoft/playwright-mcp) | 로그인은 직접, 공개 전 확인 규칙 필수 |
| 최신 문서 찾기 | [Context7](https://github.com/upstash/context7) | 라이브러리 사용법을 최신 문서로 확인 |
| 파일·폴더 | 기본 내장 도구로 충분 | — |

연결 예시:
```bash
claude mcp add playwright -- npx @playwright/mcp@latest
```

⚠️ 브라우저 MCP는 내가 로그인한 계정으로 실제 행동을 합니다. upload-checklist 스킬과 CLAUDE.md의 "공개 전 확인" 규칙을 꼭 함께 쓰세요.
